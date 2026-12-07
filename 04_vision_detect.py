# file name: 04_vision_detect.py
# [3교시] Picamera2 + YOLOv11 실시간 객체 인식 -> 대상 발견 시 LED/부저 경고

import time
import cv2
from picamera2 import Picamera2
from ultralytics import YOLO
from gpiozero import LED, TonalBuzzer
from config import PIN, FRAME_SIZE, FRAME_FORMAT, YOLO_MODEL_PATH, YOLO_IMGSZ

# ==========================================================
# [수정 구역] AI가 찾아낼 사물 이름과 정확도 기준을 바꾸세요!
# ==========================================================
TARGET_OBJECT = 'person'   # 인식할 대상 (예: 'person', 'cup', 'cell phone', 'bottle', 'stop sign')
CONFIDENCE = 0.5           # 인식 확신도 기준 (0.3 ~ 0.8)
# ==========================================================

led1 = LED(PIN['led1'])
bz = TonalBuzzer(PIN['buzzer'])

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

    print(f'=== {TARGET_OBJECT} 탐색 시작 (종료: q) ===')
    prev_time = time.time()

    try:
        while True:
            # 1. 카메라에서 최신 프레임 1장 획득
            frame = cam.capture_array()

            # 2. YOLO 인공지능 추론
            results = model.predict(frame, imgsz=YOLO_IMGSZ, conf=CONFIDENCE, verbose=False)
            r = results[0]

            # 3. 탐지된 박스 중 목표 사물이 있는지 확인
            detected = any(model.names[int(box.cls[0])] == TARGET_OBJECT for box in r.boxes)

            if detected:
                led1.on()
                bz.play('C5')
            else:
                led1.off()
                bz.stop()

            # 4. FPS 계산 및 화면 표시
            current_time = time.time()
            fps = 1.0 / (current_time - prev_time)
            prev_time = current_time

            annotated_frame = r.plot()
            cv2.putText(annotated_frame, f'FPS: {fps:.1f}', (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.imshow('AI-Rover Vision', annotated_frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except KeyboardInterrupt:
        print('\nStopped. Ctrl+C pressed.')
    except Exception as err:
        print(f'\nError : {err}')
    finally:
        cv2.destroyAllWindows()
        cam.stop()
        led1.off()
        bz.stop()
        print('Camera and program resources released safely.')

if __name__ == '__main__':
    main()
