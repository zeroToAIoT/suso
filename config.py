# file name: config.py
# AI-Rover 핀 번호 및 공통 설정 (원소스 ai-rover 기준, BCM 번호)
# 1교시 바퀴 방향 맞추기에서는 아래 PIN의 모터 핀 순서만 수정합니다.

PIN = {
    'led1': 16,
    'buzzer': 25,
    'ultra_echo': 12,
    'ultra_trigger': 13,
    'motor1': (26, 19),     # 오른쪽 앞 바퀴
    'motor2': (20, 21),     # 오른쪽 뒤 바퀴
    'motor3': (22, 27),     # 왼쪽 앞 바퀴
    'motor4': (24, 23),     # 왼쪽 뒤 바퀴
}
# ※ [바퀴 방향 맞추기]
#   1) 바퀴가 거꾸로 돌면 → 그 모터의 핀 두 개 순서를 바꾸세요.
#        예: 'motor1': (26, 19)  ->  'motor1': (19, 26)
#   2) 바퀴는 모두 앞으로 도는데 01_motor_calibration.py에서 좌회전/우회전이 반대로 돌면
#      → 오른쪽(motor1, motor2)과 왼쪽(motor3, motor4) 배선이 바뀐 것입니다.
#        motor1 <-> motor3, motor2 <-> motor4 의 핀 값을 통째로 서로 바꾸세요.

# ultrasonic sensor
MAX_DISTANCE = 1.0          # 초음파 최대 측정 거리 (m)

# camera
FRAME_SIZE = (320, 240)     # 라즈베리파이 CPU 연산에 부담이 없는 최적 해상도
FRAME_FORMAT = 'RGB888'     # Picamera2의 'RGB888'은 실제로 [B, G, R] 순서 → OpenCV/YOLO와 호환
                            # (빨간 물체가 파랗게 보이면 'BGR888'로 바꿔 보세요)

# YOLO
YOLO_MODEL_PATH = 'yolo11n.pt'
YOLO_IMGSZ = 320            # 추론 이미지 크기 (속도 최적화)
