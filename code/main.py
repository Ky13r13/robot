

from imu import ICM20948, stream_telemetry
from wireless import initialize_network



def main():

    print("============================")
    print("ROBOT EMBEDDED SYSTEM")
    print("============================")
    ap = initialize_network()
    imu = ICM20948()


    stream_telemetry(imu, ap)


if __name__ == "__main__":

    main()
