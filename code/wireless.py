import network
from secrets import SSID, PASSWORD






def initialize_network():


    wlan = network.WLAN(network.WLAN.IF_STA)
    wlan.active(False)


    ap = network.WLAN(network.WLAN.IF_AP)
    ap.active(True)

    ap.config(
        ssid=SSID,
        security=3,
        key=PASSWORD,
        channel=6
    )

    print("Access point initialized")
    print("Network:", SSID)
    print("IP:", ap.ifconfig()[0])

    return ap
