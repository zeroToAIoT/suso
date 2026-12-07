# file name: 05_flask_control_1.py
# [4교시] 스마트폰으로 AI-Rover 조종하기 (Flask 웹 리모컨 + 실시간 카메라 영상)

import socket
import threading
import time
import cv2
from flask import Flask, render_template, Response, request
from picamera2 import Picamera2
from gpiozero import LED, TonalBuzzer
from config import PIN, FRAME_SIZE, FRAME_FORMAT
import motor_module as rover

# ==========================================================
# [학생 수정 구역] 우리 조 로버의 조종 감각을 튜닝하세요!
# ==========================================================
DRIVE_SPEED = 0.5       # 전진/후진 기본 속도 (0.0 ~ 1.0, 화면 슬라이더로도 조절 가능)
TURN_SPEED = 0.5        # 제자리 회전 속도 (0.0 ~ 1.0)
HORN_NOTE = 'A4'        # 경적 소리 음계 (A3 ~ A5 사이, 예: C4, E4, G4, A4, C5)
# ==========================================================

PORT = 5000                 # 웹서버 포트 번호
WATCHDOG_TIMEOUT = 0.5      # 이 시간(초) 동안 명령이 없으면 자동 정지 (와이파이 끊김 대비)

app = Flask(__name__)
cam = Picamera2()
led1 = LED(PIN['led1'])
bz = TonalBuzzer(PIN['buzzer'])

# 전역변수 : 현재 움직임 상태와 마지막 명령 시간
moving = False
horn_on = False
last_move_time = 0.0
last_horn_time = 0.0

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

# 안전장치 : 버튼에서 손을 뗐는데 신호가 끊겼을 때를 대비해 자동 정지
def watchdog():
    global moving, horn_on
    while True:
        now = time.time()
        if moving and now - last_move_time > WATCHDOG_TIMEOUT:
            rover.move_stop()
            moving = False
        if horn_on and now - last_horn_time > WATCHDOG_TIMEOUT:
            bz.stop()
            horn_on = False
        time.sleep(0.1)

# 카메라 실시간 스트리밍을 위한 제너레이터 함수
def gen_frames():
    while True:
        frame = cam.capture_array()
        ret, buffer = cv2.imencode('.jpg', frame)
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

# ----------------- 웹 라우팅 (API) 설정 -----------------

@app.route('/')
def index():
    return render_template('control_1.html', speed=DRIVE_SPEED)

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/action/<cmd>')
def action(cmd):
    global moving, horn_on, last_move_time, last_horn_time

    # 화면 슬라이더에서 보낸 속도 (없으면 DRIVE_SPEED 사용)
    speed = request.args.get('speed', DRIVE_SPEED, type=float)
    speed = max(0.0, min(speed, 1.0))

    if cmd == 'forward':
        rover.move_forward(speed)
    elif cmd == 'backward':
        rover.move_backward(speed)
    elif cmd == 'left':
        rover.move_turn_left(TURN_SPEED)
    elif cmd == 'right':
        rover.move_turn_right(TURN_SPEED)
    elif cmd == 'stop':
        rover.move_stop()
        moving = False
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
    elif cmd == 'led':
        led1.toggle()
        return 'OK'
    else:
        return 'Unknown command', 400

    # 이동 명령이면 마지막 명령 시간 갱신 (워치독용)
    moving = True
    last_move_time = time.time()
    return 'OK'

# ----------------- 메인 실행 및 안전 코드 -----------------

def main():
    print('Initializing the camera...')
    config = cam.create_preview_configuration(
        main={'size': FRAME_SIZE, 'format': FRAME_FORMAT}
    )
    cam.configure(config)
    cam.start()

    threading.Thread(target=watchdog, daemon=True).start()

    print('-' * 40)
    print('AI-Rover 웹 리모컨 서버가 시작되었습니다!')
    print('스마트폰을 라즈베리파이와 같은 와이파이에 연결한 뒤 아래 주소로 접속하세요.')
    print(f'http://{get_ip()}:{PORT}')
    print('서버 종료 : 터미널에서 Ctrl+C')
    print('-' * 40)

    try:
        # host='0.0.0.0' : 스마트폰 등 외부 기기의 접속 허용
        app.run(host='0.0.0.0', port=PORT, debug=False, threaded=True)
    except KeyboardInterrupt:
        print('\nStopped. Ctrl+C pressed.')
    except Exception as err:
        print(f'\nError : {err}')
    finally:
        rover.cleanup_motor()
        bz.stop()
        led1.off()
        cam.stop()
        print('Hardware resources safely released.')

if __name__ == '__main__':
    main()
