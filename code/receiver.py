
import socket
import json

HOST = "192.168.4.2"
PORT = 5005


def main():

    with socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    ) as sock:

        sock.bind((HOST, PORT))

        print(f"Listening on {HOST}:{PORT}")

        while True:

            data, address = sock.recvfrom(4096)

            # Only accept packets from the robot IP
            if address[0] != "192.168.4.1":
                continue

            try:

                packet = json.loads(data.decode())

                print(packet)

            except (ValueError, UnicodeError):
                continue


if __name__ == "__main__":

    main()
