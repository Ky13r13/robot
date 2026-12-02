from servos import Servo

from time import sleep

servo = Servo(2)

try:
    while True:
        print("0")
        servo.set_angle(0)
        sleep(3)
        print("45")
        servo.set_angle(45)
        sleep(3)
        print("90")
        servo.set_angle(90)
        sleep(3)

finally:
    servo.stop()
