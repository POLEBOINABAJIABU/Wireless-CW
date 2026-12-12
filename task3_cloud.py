#!/usr/bin/env python3
"""
7COM2008 Wireless Mobile and Cloud Networking - TASK 3
Student ID : 26000733

Cloud access emulated with Mininet:
      h1 --\
            s1 ---- s2 ---- s3 ---- nat0 ---- Internet ---- render.com website
      h2 --/

  * 3 switches in a line (s1, s2, s3), 2 hosts (h1, h2) on 10.0.0.0/24
  * nat0 is Mininet's NAT node. It runs in the root namespace, so it can
    use the VM's real internet connection, and masquerades (iptables NAT)
    traffic from 10.0.0.0/24.
  * h1 and h2 use nat0 (10.0.0.254) as their default gateway.
  * Switches run in standalone mode (normal learning switches), so no
    OpenFlow controller is needed.

Run:  sudo python3 task3_cloud.py
Then: xterm h1   ->   curl -I https://<your-site>.onrender.com
                       lynx https://<your-site>.onrender.com
"""

from mininet.net import Mininet
from mininet.node import OVSKernelSwitch
from mininet.cli import CLI
from mininet.log import setLogLevel, info

GATEWAY = '10.0.0.254'
SITE_URL = 'https://YOUR-SITE.onrender.com'   # <- put your render.com URL here


def cloud():
    net = Mininet(controller=None, switch=OVSKernelSwitch,
                  ipBase='10.0.0.0/24', autoSetMacs=True)

    info('*** Adding hosts\n')
    h1 = net.addHost('h1', ip='10.0.0.1/24')
    h2 = net.addHost('h2', ip='10.0.0.2/24')

    info('*** Adding 3 switches (standalone learning switches)\n')
    s1 = net.addSwitch('s1', failMode='standalone')
    s2 = net.addSwitch('s2', failMode='standalone')
    s3 = net.addSwitch('s3', failMode='standalone')

    info('*** Adding NAT gateway to the internet\n')
    # connect=False: we link it to s3 ourselves (Figure 3: cloud after s3)
    nat0 = net.addNAT('nat0', connect=False, ip=GATEWAY + '/24')

    info('*** Creating links\n')
    net.addLink(h1, s1)
    net.addLink(h2, s1)
    net.addLink(s1, s2)
    net.addLink(s2, s3)
    net.addLink(s3, nat0)

    info('*** Starting network\n')
    net.start()

    info('*** Setting default route on hosts via NAT %s\n' % GATEWAY)
    for h in (h1, h2):
        h.setDefaultRoute('via %s' % GATEWAY)

    info('\n*** Quick checks to run in the CLI / h1 xterm:\n'
         '    h1 ip route                       (default via %s)\n'
         '    h1 ping -c 3 8.8.8.8              (internet by IP)\n'
         '    h1 ping -c 3 google.com           (DNS works)\n'
         '    xterm h1\n'
         '      curl -I %s\n'
         '      lynx %s\n\n' % (GATEWAY, SITE_URL, SITE_URL))

    CLI(net)
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    cloud()
