# file name: 02_buzzer_led.py
# [1교시] LED 웰컴 라이트 + 부저 출발 멜로디

from time import sleep
from gpiozero import LED, TonalBuzzer
from config import PIN

# ==========================================================
# [수정 구역] 나만의 출발 신호등과 알림음을 만들어 보세요!
# ==========================================================
BLINK_COUNT = 3                        # LED 깜빡임 횟수
BLINK_SPEED = 0.2                      # 깜빡임 간격 (초)
MELODY = ['C4', 'E4', 'G4', 'C5']      # 연주할 음계 (A3 ~ A5 사이, 예: C4, D4, E4, F4, G4, A4, B4, C5)
NOTE_DURATION = 0.25                   # 음표 길이 (초)
# ==========================================================

led1 = LED(PIN["led1"])
bz = TonalBuzzer(PIN["buzzer"])

def main():
    print('Press Ctrl+C to stop')
    print('-'*30)

    print('웰컴 라이트 작동!')
    for _ in range(BLINK_COUNT):
        led1.on()
        sleep(BLINK_SPEED)
        led1.off()
        sleep(BLINK_SPEED)

    print('출발 멜로디 연주!')
    for note in MELODY:
        bz.play(note)
        sleep(NOTE_DURATION)
    bz.stop()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Stopped. ctrl+c pressed.')
    except Exception as err:
        print(f'Error : {err}')
    finally:
        print('LED, Buzzer stopped')
        led1.off()
        bz.stop()
