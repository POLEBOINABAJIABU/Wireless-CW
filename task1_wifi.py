#!/usr/bin/env python3
"""
7COM2008 Wireless Mobile and Cloud Networking - TASK 1
Student ID : 26000733
Assigned UDP port : 5640

Wi-Fi network emulated with Mininet-WiFi:
  * 2 access points (AP1, AP2), model D-Link DI524, WPA2, failMode standalone
  * AP1 and AP2 joined by a wired (physical) link -> linear topology
  * 2 stations (STA1 and UDP) on a Class C private network 192.168.10.0/24
  * STA1 moves from AP1's cell to AP2's cell between t=10 s and t=20 s
    (min_v=1, max_v=5). Roaming is done by wpa_supplicant background scanning
    (bgscan), so STA1 re-associates to the stronger AP2 after the move.

Run:   sudo python3 task1_wifi.py
       (add -p to start without the GUI graph)
"""

import sys

from mininet.log import setLogLevel, info
from mn_wifi.net import Mininet_wifi
from mn_wifi.cli import CLI
from mn_wifi.link import wmediumd
from mn_wifi.wmediumdConnector import interference

STUDENT_ID = '26000733'      # used as the WPA2 password (brief requirement)
SSID = 'UH-WiFi'             # same SSID on both APs so STA1 can roam
UDP_PORT = 5640              # individually assigned port (allocation list)


def topology(args):
    # wmediumd + interference: signal strength depends on real distance, so
    # STA1 sees AP1 get weaker and AP2 get stronger as it moves.
    net = Mininet_wifi(link=wmediumd, wmediumd_mode=interference)

    info('*** Creating stations (Class C 192.168.10.0/24)\n')
    # STA1 has no fixed position: its start/end points come from the
    # mobility calls below. bgscan makes it scan every 5 s when the signal
    # falls below -60 dBm and roam to a better AP.
    sta1 = net.addStation('sta1', mac='00:00:00:00:02:01',
                          ip='192.168.10.1/24',
                          passwd=STUDENT_ID, encrypt='wpa2',
                          min_v=1, max_v=5,
                          bgscan_threshold=-60, s_inverval=5,
                          l_interval=10, bgscan_module='simple')
    udp = net.addStation('UDP', mac='00:00:00:00:02:02',
                         ip='192.168.10.2/24',
                         passwd=STUDENT_ID, encrypt='wpa2',
                         position='80,35,0')

    info('*** Creating access points (DI524, WPA2, standalone)\n')
    # Channels 1 and 11 do not overlap in the 2.4 GHz band.
    ap1 = net.addAccessPoint('ap1', mac='00:00:00:00:01:01', ssid=SSID,
                             mode='g', channel='1', model='DI524',
                             range=30, position='20,50,0',
                             passwd=STUDENT_ID, encrypt='wpa2',
                             failMode='standalone', datapath='user')
    ap2 = net.addAccessPoint('ap2', mac='00:00:00:00:01:02', ssid=SSID,
                             mode='g', channel='11', model='DI524',
                             range=30, position='70,50,0',
                             passwd=STUDENT_ID, encrypt='wpa2',
                             failMode='standalone', datapath='user')

    info('*** Configuring propagation model\n')
    net.setPropagationModel(model='logDistance', exp=3.5)

    info('*** Configuring nodes\n')
    net.configureNodes()

    info('*** Creating the wired AP1 <-> AP2 link (linear topology)\n')
    net.addLink(ap1, ap2)

    if '-p' not in args:
        net.plotGraph(min_x=0, min_y=0, max_x=100, max_y=80)

    info('*** Configuring mobility for STA1\n')
    # 45 m in 10 s = 4.5 m/s, inside the min_v=1 / max_v=5 limits.
    net.startMobility(time=0, mob_rep=1, reverse=False)
    net.mobility(sta1, 'start', time=10, position='20,30,0')
    net.mobility(sta1, 'stop', time=20, position='65,30,0')
    net.stopMobility(time=21)

    info('*** Starting network\n')
    net.build()
    # failMode=standalone: the APs act as learning bridges, no controller.
    ap1.start([])
    ap2.start([])

    info('\n*** Useful commands:\n'
         '    sta1 iw dev sta1-wlan0 link        (which AP is STA1 on?)\n'
         '    sta1 ping -c 5 192.168.10.2        (STA1 -> UDP)\n'
         '    xterm sta1 UDP\n'
         '    UDP : iperf -s -u -p %d -i 1\n'
         '    sta1: iperf -c 192.168.10.2 -u -p %d -b 10M -t 120 -i 1\n\n'
         % (UDP_PORT, UDP_PORT))

    info('*** Running CLI\n')
    CLI(net)

    info('*** Stopping network\n')
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    topology(sys.argv)
