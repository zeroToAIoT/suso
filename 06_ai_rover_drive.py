# file name: 06_ai_rover_drive.py
# [4교시 시범] 피지컬 AI 통합 자율주행 : YOLO 긴급 정지 + 초음파 장애물 회피

import time
import threading
import cv2
from picamera2 import Picamera2
from ultralytics import YOLO
from gpiozero import DistanceSensor, LED, TonalBuzzer
from config import PIN, MAX_DISTANCE, FRAME_SIZE, FRAME_FORMAT, YOLO_MODEL_PATH, YOLO_IMGSZ
import motor_module as rover

# ==========================================================
# [수정 구역] 조별 최적의 자율주행 파라미터를 세팅하세요!
# ==========================================================
DRIVE_SPEED = 0.4           # 기본 주행 속도 (0.0 ~ 1.0)
TURN_SPEED = 0.5            # 장애물 회피 회전 속도 (0.0 ~ 1.0)
TURN_TIME = 0.4             # 회피 회전 시간 (초)
STOP_DISTANCE = 0.25        # 초음파 회피 작동 거리 (단위: m, 0.25 = 25cm)
STOP_OBJECT = 'stop sign'   # 발견 시 즉시 정지할 AI 인식 대상 (예: 'stop sign', 'cup', 'bottle')
                            # ※ 'person'으로 하면 주변 친구들이 화면에 잡혀 계속 멈출 수 있어요
CONFIDENCE = 0.5            # 인식 확신도 기준 (0.3 ~ 0.8)
SHOW_WINDOW = True          # 카메라 화면 표시 여부 (화면 없이 SSH로 실행하면 False)
# ==========================================================

ultra_sensor = DistanceSensor(echo=PIN['ultra_echo'], trigger=PIN['ultra_trigger'],
                              max_distance=MAX_DISTANCE)
led1 = LED(PIN['led1'])
bz = TonalBuzzer(PIN['buzzer'])

# 전역변수 : AI 인지 결과와 화면에 보여줄 최신 영상
ai_stop = False             # STOP_OBJECT 인식 여부
latest_frame = None         # YOLO 박스가 그려진 최신 영상
frame_lock = threading.Lock()

# [인지 스레드] 카메라 + YOLO
# YOLO는 느리기 때문에(1초에 몇 장) 따로 돌리고,
# 메인 루프는 초음파를 0.05초마다 확인해 장애물에 빨리 반응합니다.
def vision_loop(cam, model):
    global ai_stop, latest_frame
    while True:
        frame = cam.capture_array()
        results = model.predict(frame, imgsz=YOLO_IMGSZ, conf=CONFIDENCE, verbose=False)
        r = results[0]
        ai_stop = any(model.names[int(box.cls[0])] == STOP_OBJECT for box in r.boxes)
        with frame_lock:
            latest_frame = r.plot()

def main():
    print('1. YOLO 모델 로딩 중...')
    model = YOLO(YOLO_MODEL_PATH)

    print('2. 카메라 초기화 중...')
    cam = Picamera2()
    config = cam.create_preview_configuration(
        main={'size': FRAME_SIZE, 'format': FRAME_FORMAT}
    )
    cam.configure(config)
    cam.start()

    threading.Thread(target=vision_loop, args=(cam, model), daemon=True).start()

    print('=== AI-Rover 자율주행 시작 (종료: Ctrl+C) ===')
    print('경고: 2초 뒤 로봇이 움직입니다!')
    time.sleep(2)

    try:
        while True:
            # [인지] 초음파 거리 (AI 인식 결과 ai_stop은 vision_loop가 계속 갱신)
            distance = ultra_sensor.distance   # 단위: m

            # [판단 + 제어] 우선순위: AI 정지 > 초음파 회피 > 전진
            if ai_stop:
                # 1순위: 비전 AI 정지 대상 감지 -> 즉시 정지 및 경고
                rover.move_stop()
                led1.on()
                bz.play('E5')
                print(f'[AI 정지] {STOP_OBJECT} 감지됨!          ', end='\r')
            elif distance <= STOP_DISTANCE:
                # 2순위: 초음파 근접 장애물 감지 -> 제자리 우회전 회피
                bz.stop()
                led1.on()
                print(f'[장애물 회피] 전방 {distance:.2f} m -> 우회전', end='\r')
                rover.move_turn_right(TURN_SPEED)
                time.sleep(TURN_TIME)
                rover.move_stop()
            else:
                # 정상 전진 주행
                led1.off()
                bz.stop()
                rover.move_forward(DRIVE_SPEED)

            if SHOW_WINDOW:
                with frame_lock:
                    frame = latest_frame
                if frame is not None:
                    cv2.imshow('AI-Rover Drive', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

            time.sleep(0.05)

    except KeyboardInterrupt:
        print('\nStopped. Ctrl+C pressed.')
    except Exception as err:
        print(f'\nError : {err}')
    finally:
        rover.cleanup_motor()
        led1.off()
        bz.stop()
        ultra_sensor.close()
        cam.stop()
        cv2.destroyAllWindows()
        print('Resources released safely.')

if __name__ == '__main__':
    main()
