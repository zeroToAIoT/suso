# file name: 03_ultrasonic_stop.py
# [2교시] 초음파 센서 스마트 긴급 제동 (AEB)

from time import sleep, time
from gpiozero import DistanceSensor, LED, TonalBuzzer
from config import PIN, MAX_DISTANCE
import motor_module as rover

# ==========================================================
# [학생 수정 구역] 주행 속도와 제동 거리를 입력하세요!
# ==========================================================
DRIVE_SPEED = 0.4        # 평상시 주행 속도 (0.0 ~ 1.0)
STOP_DISTANCE = 0.15     # 장애물 앞 몇 m에서 멈출지 설정 (단위: m, 0.15 = 15cm)
# ==========================================================

BEEP_TIME = 0.3          # 정지 순간 경고음 길이 (초)

ultra_sensor = DistanceSensor(echo=PIN['ultra_echo'], trigger=PIN['ultra_trigger'],
                              max_distance=MAX_DISTANCE)
led1 = LED(PIN['led1'])
bz = TonalBuzzer(PIN['buzzer'])

def main():
    print('Press Ctrl+C to stop')
    print('-'*30)

    stopped = False         # 지금 긴급 정지 상태인지
    beep_end = 0.0          # 경고음을 끌 시각

    while True:
        distance = ultra_sensor.distance   # 단위: m

        if distance <= STOP_DISTANCE:
            # 장애물 감지 -> 긴급 정지 + 경고
            rover.move_stop()
            led1.on()
            if not stopped:
                # 처음 멈추는 순간에만 '삑' 하고 짧게 경고음
                bz.play('A4')
                beep_end = time() + BEEP_TIME
                stopped = True
            print(f'전방 거리: {distance:.2f} m -> 장애물 감지! 긴급 정지!', end='\r')
        else:
            # 정상 전진 주행
            led1.off()
            stopped = False
            rover.move_forward(DRIVE_SPEED)
            print(f'전방 거리: {distance:.2f} m -> 주행 중             ', end='\r')

        if time() > beep_end:
            bz.stop()

        sleep(0.05)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nStopped. ctrl+c pressed.')
    except Exception as err:
        print(f'\nError : {err}')
    finally:
        rover.cleanup_motor()
        led1.off()
        bz.stop()
        ultra_sensor.close()
        print('Resources released safely.')
