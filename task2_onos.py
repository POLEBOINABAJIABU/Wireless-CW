#!/usr/bin/env python3
"""
7COM2008 Wireless Mobile and Cloud Networking - TASK 2
Student ID : 26000733
Assigned TCP pair : client H3  ->  server Server 1,  TCP port 1184

Campus SDN network emulated with Mininet and controlled by ONOS
(remote controller, OpenFlow 1.3).

  * One switch per lecture room (A-F) and one switch in the server room
  * One PC per lecture room (H1-H6), two servers in the server room
  * All hosts on the Class B network 172.16.0.0/16
  * Switches joined in a RING:
        A - B - C - D  (old building)  - Server room -  F - E  (new building) - back to A

Run (ONOS must already be running with the openflow and fwd apps active):
       sudo python3 task2_onos.py                # ONOS on 127.0.0.1
       sudo python3 task2_onos.py 172.17.0.2     # ONOS at another IP
"""

import sys

from mininet.net import Mininet
from mininet.node import RemoteController, OVSKernelSwitch
from mininet.link import TCLink
from mininet.cli import CLI
from mininet.log import setLogLevel, info

ONOS_IP = sys.argv[1] if len(sys.argv) > 1 else '127.0.0.1'
ONOS_PORT = 6653
TCP_PORT = 1184

# name, IP (Class B /16), MAC, room, switch it plugs into
HOSTS = [
    ('h1', '172.16.1.1/16', '00:00:00:00:00:01', 'Lecture Room A', 's1'),
    ('h2', '172.16.1.2/16', '00:00:00:00:00:02', 'Lecture Room B', 's2'),
    ('h3', '172.16.1.3/16', '00:00:00:00:00:03', 'Lecture Room C', 's3'),
    ('h4', '172.16.1.4/16', '00:00:00:00:00:04', 'Lecture Room D', 's4'),
    ('h5', '172.16.2.5/16', '00:00:00:00:00:05', 'Lecture Room E', 's5'),
    ('h6', '172.16.2.6/16', '00:00:00:00:00:06', 'Lecture Room F', 's6'),
    ('server1', '172.16.10.1/16', '00:00:00:00:00:11', 'Server Room', 's7'),
    ('server2', '172.16.10.2/16', '00:00:00:00:00:12', 'Server Room', 's7'),
]

# switch name, datapath ID, location
SWITCHES = [
    ('s1', '0000000000000001', 'Lecture Room A (old building)'),
    ('s2', '0000000000000002', 'Lecture Room B (old building)'),
    ('s3', '0000000000000003', 'Lecture Room C (old building)'),
    ('s4', '0000000000000004', 'Lecture Room D (old building)'),
    ('s5', '0000000000000005', 'Lecture Room E (new building)'),
    ('s6', '0000000000000006', 'Lecture Room F (new building)'),
    ('s7', '0000000000000007', 'Server Room'),
]

# Ring order: s1-s2-s3-s4-s7-s6-s5-s1
RING = ['s1', 's2', 's3', 's4', 's7', 's6', 's5']


def campus():
    net = Mininet(controller=None, switch=OVSKernelSwitch,
                  link=TCLink, autoSetMacs=False)

    info('*** Adding ONOS as remote controller at %s:%d\n'
         % (ONOS_IP, ONOS_PORT))
    onos = net.addController('onos', controller=RemoteController,
                             ip=ONOS_IP, port=ONOS_PORT)

    info('*** Adding switches (OpenFlow 1.3)\n')
    sw = {}
    for name, dpid, _room in SWITCHES:
        sw[name] = net.addSwitch(name, dpid=dpid, protocols='OpenFlow13')

    info('*** Adding hosts and servers\n')
    for name, ip, mac, _room, s in HOSTS:
        host = net.addHost(name, ip=ip, mac=mac)
        net.addLink(host, sw[s], bw=100)

    info('*** Building the ring between rooms\n')
    for i, s in enumerate(RING):
        nxt = RING[(i + 1) % len(RING)]       # last switch closes the ring
        net.addLink(sw[s], sw[nxt], bw=1000)

    info('*** Starting network\n')
    net.build()
    onos.start()
    for s in sw.values():
        s.start([onos])

    info('\n*** Address plan\n')
    for name, ip, mac, room, s in HOSTS:
        info('    %-8s %-16s %s  %-15s on %s\n' % (name, ip, mac, room, s))

    info('\n*** Useful commands:\n'
         '    pingall                         (also lets ONOS discover hosts)\n'
         '    xterm h3 server1\n'
         '    server1: iperf -s -p %d -i 1\n'
         '    h3     : iperf -c 172.16.10.1 -p %d -t 120 -i 1\n\n'
         % (TCP_PORT, TCP_PORT))

    CLI(net)
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    campus()
