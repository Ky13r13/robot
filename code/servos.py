
from machine import Pin, PWM
from time import sleep


class Servo:
    def __init__(self, pin):
        self.pwm = PWM(Pin(pin), freq=50)
        self.min_pulse = 1000
        self.max_pulse = 2000
        self.max_angle = 90

    def set_angle(self, angle):
        angle = max(0, min(self.max_angle, angle))

        pulse = self.min_pulse + (
            angle / self.max_angle
        ) * (self.max_pulse - self.min_pulse)

        self.pwm.duty_ns(int(pulse * 1000))
        print(self.pwm.duty_ns())
        print(self.pwm.freq())
    def stop(self):
        self.pwm.deinit()


