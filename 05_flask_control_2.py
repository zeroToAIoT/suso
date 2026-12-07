# file name: 05_flask_control_2.py
# [4교시] 스마트폰 조종 + AI 안전 보조 (초음파 / YOLO가 위험을 감지하면 전진 차단)

import socket
import threading
import time
import cv2
from flask import Flask, render_template, Response, request, jsonify
from picamera2 import Picamera2
from ultralytics import YOLO
from gpiozero import DistanceSensor, LED, TonalBuzzer
from config import PIN, MAX_DISTANCE, FRAME_SIZE, FRAME_FORMAT, YOLO_MODEL_PATH, YOLO_IMGSZ
import motor_module as rover

# ==========================================================
# [학생 수정 구역] 우리 조 로버의 조종 감각과 안전 기준을 튜닝하세요!
# ==========================================================
DRIVE_SPEED = 0.5           # 전진/후진 기본 속도 (0.0 ~ 1.0, 화면 슬라이더로도 조절 가능)
TURN_SPEED = 0.5            # 제자리 회전 속도 (0.0 ~ 1.0)
HORN_NOTE = 'A4'            # 경적 소리 음계 (A3 ~ A5 사이)
STOP_DISTANCE = 0.2         # 이 거리 안에 장애물이 있으면 전진 차단 (단위: m, 0.2 = 20cm)
STOP_OBJECT = 'stop sign'   # 화면에 보이면 전진 차단할 AI 인식 대상 (예: 'stop sign', 'cup', 'bottle')
                            # ※ 'person'으로 하면 주변 친구들이 화면에 잡혀 계속 차단될 수 있어요
CONFIDENCE = 0.5            # 인식 확신도 기준 (0.3 ~ 0.8)
# ==========================================================

PORT = 5000                 # 웹서버 포트 번호
WATCHDOG_TIMEOUT = 0.5      # 이 시간(초) 동안 명령이 없으면 자동 정지 (와이파이 끊김 대비)

app = Flask(__name__)
cam = Picamera2()
ultra_sensor = DistanceSensor(echo=PIN['ultra_echo'], trigger=PIN['ultra_trigger'],
                              max_distance=MAX_DISTANCE)
led1 = LED(PIN['led1'])
bz = TonalBuzzer(PIN['buzzer'])

# 전역변수 : 움직임 상태, 센서/AI 인지 결과, 최신 영상
moving = None               # 현재 이동 명령 ('forward', 'backward', 'left', 'right' 또는 None)
horn_on = False
last_move_time = 0.0
last_horn_time = 0.0
distance = MAX_DISTANCE     # 초음파 거리 (m)
object_detected = False     # STOP_OBJECT 인식 여부
latest_jpeg = None          # 웹으로 보낼 최신 영상 (YOLO 박스 포함)
frame_lock = threading.Lock()

# 스마트폰에서 같은 와이파이로 접속할 라즈베리파이 IP 주소 찾기
def get_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        return s.getsockname()[0]
    except OSError:
        return '127.0.0.1'
    finally:
        s.close()

# 위험 판단 : 초음파 근접 장애물 또는 AI 정지 대상 인식
def is_danger():
    return distance <= STOP_DISTANCE or object_detected

# [인지 스레드 1] 카메라 + YOLO : 정지 대상 인식 및 웹 영상 준비
def vision_loop(model):
    global latest_jpeg, object_detected
    while True:
        frame = cam.capture_array()
        results = model.predict(frame, imgsz=YOLO_IMGSZ, conf=CONFIDENCE, verbose=False)
        r = results[0]

        found = any(model.names[int(box.cls[0])] == STOP_OBJECT for box in r.boxes)
        ret, buffer = cv2.imencode('.jpg', r.plot())

        with frame_lock:
            latest_jpeg = buffer.tobytes()
        object_detected = found

# [인지 + 판단 스레드 2] 초음파 감시 + 워치독 : 위험하면 전진 중인 로버를 즉시 정지
def safety_loop():
    global distance, moving, horn_on
    while True:
        distance = ultra_sensor.distance
        danger = is_danger()
        led1.value = danger     # 위험하면 LED 켜기

        now = time.time()
        if moving == 'forward' and danger:
            rover.move_stop()
            moving = None
            print(f'[AI 안전 보조] 전진 차단! (거리: {distance:.2f} m, {STOP_OBJECT}: {object_detected})')
        if moving and now - last_move_time > WATCHDOG_TIMEOUT:
            rover.move_stop()
            moving = None
        if horn_on and now - last_horn_time > WATCHDOG_TIMEOUT:
            bz.stop()
            horn_on = False

        time.sleep(0.05)

# 웹으로 최신 영상을 계속 보내는 제너레이터 함수
def gen_frames():
    while True:
        with frame_lock:
            jpeg = latest_jpeg
        if jpeg is not None:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + jpeg + b'\r\n')
        time.sleep(0.05)

# ----------------- 웹 라우팅 (API) 설정 -----------------

@app.route('/')
def index():
    return render_template('control_2.html', speed=DRIVE_SPEED, target=STOP_OBJECT)

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/status')
def status():
    # 화면 상단 상태 표시줄용 데이터
    return jsonify(distance=round(distance, 2), detected=object_detected, danger=is_danger())

@app.route('/action/<cmd>')
def action(cmd):
    global moving, horn_on, last_move_time, last_horn_time

    speed = request.args.get('speed', DRIVE_SPEED, type=float)
    speed = max(0.0, min(speed, 1.0))

    if cmd == 'forward':
        if is_danger():
            # AI 안전 보조 : 위험할 때는 전진 명령 무시 (후진/회전으로 빠져나오기)
            rover.move_stop()
            moving = None
            return 'BLOCKED'
        rover.move_forward(speed)
    elif cmd == 'backward':
        rover.move_backward(speed)
    elif cmd == 'left':
        rover.move_turn_left(TURN_SPEED)
    elif cmd == 'right':
        rover.move_turn_right(TURN_SPEED)
    elif cmd == 'stop':
        rover.move_stop()
        moving = None
        return 'OK'
    elif cmd == 'horn':
        bz.play(HORN_NOTE)
        horn_on = True
        last_horn_time = time.time()
        return 'OK'
    elif cmd == 'horn_off':
        bz.stop()
        horn_on = False
        return 'OK'
    else:
        return 'Unknown command', 400

    moving = cmd
    last_move_time = time.time()
    return 'OK'

# ----------------- 메인 실행 및 안전 코드 -----------------

def main():
    print('1. YOLO 모델 로딩 중...')
    model = YOLO(YOLO_MODEL_PATH)

    print('2. 카메라 초기화 중...')
    config = cam.create_preview_configuration(
        main={'size': FRAME_SIZE, 'format': FRAME_FORMAT}
    )
    cam.configure(config)
    cam.start()

    threading.Thread(target=vision_loop, args=(model,), daemon=True).start()
    threading.Thread(target=safety_loop, daemon=True).start()

    print('-' * 40)
    print('AI-Rover 웹 리모컨 (AI 안전 보조) 서버가 시작되었습니다!')
    print('스마트폰을 라즈베리파이와 같은 와이파이에 연결한 뒤 아래 주소로 접속하세요.')
    print(f'http://{get_ip()}:{PORT}')
    print('서버 종료 : 터미널에서 Ctrl+C')
    print('-' * 40)

    try:
        app.run(host='0.0.0.0', port=PORT, debug=False, threaded=True)
    except KeyboardInterrupt:
        print('\nStopped. Ctrl+C pressed.')
    except Exception as err:
        print(f'\nError : {err}')
    finally:
        rover.cleanup_motor()
        bz.stop()
        led1.off()
        ultra_sensor.close()
        cam.stop()
        print('Hardware resources safely released.')

if __name__ == '__main__':
    main()
