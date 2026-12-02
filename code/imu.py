import socket
from machine import Pin, I2C

import struct
import json
import gc
import errno
from time import sleep_ms, ticks_diff, ticks_ms

PC_IP = "192.168.4.2"
PC_PORT = 5005
SDA_PIN = 13
SCL_PIN = 14
I2C_FREQ = 100000

IMU_ADDR = 0x69
SAMPLE_PERIOD = 200  # milliseconds


class ICM20948:

    def __init__(self):

        self.address = IMU_ADDR

        self.i2c = I2C(
            0,
            sda=Pin(SDA_PIN),
            scl=Pin(SCL_PIN),
            freq=I2C_FREQ
        )

        self.initialize()

    def write(self, register, value):

        self.i2c.writeto_mem(
            self.address,
            register,
            bytes([value])
        )

    def read(self, register, length):

        return self.i2c.readfrom_mem(
            self.address,
            register,
            length
        )

    def bank(self, number):

        self.write(0x7F, number << 4)

    def initialize(self):

        devices = self.i2c.scan()

        if self.address not in devices:
            raise RuntimeError("IMU not detected")

        self.bank(0)

        whoami = self.read(0x00, 1)[0]

        if whoami != 0xEA:
            raise RuntimeError("Invalid IMU identity")

        # Reset device
        self.write(0x06, 0x80)
        sleep_ms(100)

        # Wake device and enable sensors
        self.write(0x06, 0x01)
        self.write(0x07, 0x00)
        sleep_ms(100)

        # Configure sensor ranges
        self.bank(2)

        # Gyroscope: +/- 500 deg/s
        self.write(0x01, 0x1B)

        # Accelerometer: +/- 4 g
        self.write(0x14, 0x1B)

        self.bank(0)

        print("ICM-20948 initialized")

    def telemetry(self):

        data = self.read(0x2D, 12)

        ax, ay, az, gx, gy, gz = struct.unpack(
            ">hhhhhh", data
        )

        accel = [
            ax / 8192,
            ay / 8192,
            az / 8192
        ]

        gyro = [
            gx / 65.5,
            gy / 65.5,
            gz / 65.5
        ]

        return accel, gyro




def stream_telemetry(imu, ap):

    sock = socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    )

    destination = (PC_IP, PC_PORT)

    sequence = 0
    last_sample = ticks_ms()

    print("Telemetry transmitter initialized")
    print("Destination:", destination)

    try:

        while True:

            # Wait until a wireless client connects
            if not ap.status("stations"):
                sleep_ms(250)
                last_sample = ticks_ms()
                continue

            now = ticks_ms()

            if ticks_diff(now, last_sample) < SAMPLE_PERIOD:
                sleep_ms(1)
                continue

            last_sample = now

            accel, gyro = imu.telemetry()

            packet = {
                "sequence": sequence,
                "timestamp": now,
                "accel": accel,
                "gyro": gyro
            }

            try:

                sock.sendto(
                    json.dumps(packet).encode(),
                    destination
                )

                sequence += 1

            except OSError as error:

                if error.args[0] == errno.ENOMEM:
                    gc.collect()

                    print("Free heap:", gc.mem_free(), "bytes")

                    sleep_ms(500)

                else:
                    print("Transmission error:", error)
                    sleep_ms(250)

    finally:

        sock.close()
