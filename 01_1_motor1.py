# file name : 01_1_motor1.py
# [1교시] 모터 1번 테스트 (앞으로 회전)
# ※ 로버를 손으로 들거나 받침대에 올려 바퀴를 바닥에서 띄운 상태로 실행하세요!

from signal import pause
from gpiozero import Motor
from config import PIN

motor1 = Motor(PIN['motor1'][0], PIN['motor1'][1])

print('Press Ctrl+C to stop')
print('-'*30)

try:
    motor1.forward()
    print('Motor 1 Forward : 바퀴가 앞으로 도는지 확인하세요')
    pause()     # Ctrl+C를 누를 때까지 그대로 대기 (CPU를 쓰지 않음)
except KeyboardInterrupt:
    print('Stopped. ctrl+c pressed.')
except Exception as err:
    print(f'Error : {err}')
finally:
    print('Motor1 stopped')
    motor1.stop()
