# file name: 01_motor_calibration.py
# [1교시] AI-Rover 워밍업 : 전진 -> 후진 -> 제자리 좌회전 -> 제자리 우회전

from time import sleep
import motor_module as rover

# ==========================================================
# [수정 구역] 테스트 속도와 시간을 바꿔 보세요!
# ==========================================================
TEST_SPEED = 0.5        # 테스트 주행 속도 (0.0 ~ 1.0)
TEST_DURATION = 1.5     # 각 동작 시간 (초)
# ==========================================================

def warming_up():
    actions = [
        ('전진', rover.move_forward),
        ('후진', rover.move_backward),
        ('제자리 좌회전', rover.move_turn_left),
        ('제자리 우회전', rover.move_turn_right),
    ]

    for i, (name, action) in enumerate(actions, start=1):
        print(f'[{i}/{len(actions)}] {name} (속도: {TEST_SPEED})')
        action(TEST_SPEED)
        sleep(TEST_DURATION)
        rover.move_stop()
        sleep(1)  # 동작 사이에 1초 휴식 (모터 보호)

def main():
    print('Press Ctrl+C to stop')
    print('-'*30)
    print('경고: 2초 뒤 로봇이 움직입니다!')
    sleep(2)  # 안전을 위해 시작 전 2초 대기

    print('\n=== AI-Rover 워밍업 시작 ===')
    warming_up()

    print('\n=== 워밍업 완료! 모든 동작이 정상이면 02번 파일로 넘어가세요. ===')
    print('※ 좌회전/우회전이 반대로 돌았다면 config.py 아래쪽 [바퀴 방향 맞추기] 2)번을 보세요.')

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Stopped. ctrl+c pressed.')
    except Exception as err:
        print(f'Error : {err}')
    finally:
        print('Motor stopped')
        rover.cleanup_motor()
