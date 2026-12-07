# file name: motor_module.py
# AI-Rover 모터 제어 모듈 (원소스 ai-rover/motor_module.py 기준)

from gpiozero import Motor, Robot
from config import PIN

# AI-Rover 모터 핀 번호 설정 (GPIO 핀 번호)
motor1 = Motor(*PIN['motor1'])
motor2 = Motor(*PIN['motor2'])
motor3 = Motor(*PIN['motor3'])
motor4 = Motor(*PIN['motor4'])

# AI-Rover 오른쪽 축, 왼쪽 축 설정
right_motors = Robot(motor1, motor2)
left_motors = Robot(motor3, motor4)

MIN_SPEED_RIGHT = 0.3             # right wheel 최소 속도 (0.0 ~ 1.0)
MIN_SPEED_LEFT = 0.3              # left wheel 최소 속도 (0.0 ~ 1.0)

def map_speed(logical_speed, min_speed):
    if logical_speed == 0.0:
        return 0.0

    # 0.0 ~ 1.0 사이로 값 제한 (오류 방지)
    if logical_speed > 1.0:
        logical_speed = 1.0
    elif logical_speed < 0.0:
        logical_speed = 0.0

    # 선형 매핑 공식 적용
    physical_speed = min_speed + (logical_speed * (1.0 - min_speed))

    return physical_speed

# AI-Rover forward
def move_forward(current_speed):
    right_speed = map_speed(current_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(current_speed, MIN_SPEED_LEFT)
    right_motors.forward(speed=right_speed)
    left_motors.forward(speed=left_speed)

# AI-Rover backward
def move_backward(current_speed):
    right_speed = map_speed(current_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(current_speed, MIN_SPEED_LEFT)
    right_motors.backward(speed=right_speed)
    left_motors.backward(speed=left_speed)

# AI-Rover turn left (제자리 좌회전)
def move_turn_left(current_speed):
    right_speed = map_speed(current_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(current_speed, MIN_SPEED_LEFT)
    right_motors.forward(speed=right_speed)
    left_motors.backward(speed=left_speed)

# AI-Rover turn right (제자리 우회전)
def move_turn_right(current_speed):
    right_speed = map_speed(current_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(current_speed, MIN_SPEED_LEFT)
    right_motors.backward(speed=right_speed)
    left_motors.forward(speed=left_speed)

# AI-Rover stop
def move_stop():
    right_motors.stop()
    left_motors.stop()

# AI-Rover motor cleanup
def cleanup_motor():
    move_stop()
    print('AI-Rover motors cleaned up')
