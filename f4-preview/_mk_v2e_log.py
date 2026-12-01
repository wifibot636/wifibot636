# -*- coding: utf-8 -*-
"""生成 v2e 串口日志样例（离线推演；字段与 race_demo.c v2e2 的 1Hz 行一致）。"""
import io

P = r'E:\6_harness\car-edc\f4-preview\serial_log_v2e_sample.txt'
lines = []
lines.append('[USB] CDC configured, log start')
lines.append('[SYS] board=VALIDATION build=v3.1')
lines.append('[RACE] demo init spi=24M presc=2 frame_ms=30 auto=1')
lines.append('[RACE] keymap=DEV thr=PC13 brk=PB0 steer=ENC mode=PA8')
lines.append('[RACE] clk hclk=96000000 pclk1=48000000 pclk2=96000000 cr1=0x0348')
lines.append('[RACE] spitest bytes=4096 us=1420 MBps=2.8 presc=2')
lines.append('[RACE] spitest bytes=640 us=238 MBps=2.6 presc=2')
lines.append('[RACE] spitest bytes=528 us=198 MBps=2.6 presc=2')
lines.append('[RACE] spitest dma bytes=4096 us=1420')
lines.append('[RACE] spitest bytes=4096 us=2840 MBps=1.4 presc=4')
lines.append('[RACE] init presc=2 spi_ok=0 ram=3932 batch=1 dma=1 cl15fps=1')
lines.append('[RACE] prof f=1 draw=7800 spi=15200 tot=23100 bands=18')
lines.append('[RACE] prof f=2 draw=7450 spi=15100 tot=22600 bands=18')
lines.append('[RACE] prof f=3 draw=7210 spi=15050 tot=22300 bands=18')
lines.append('[RACE] state=COUNTDOWN')
lines.append('[RACE] state=RACE laps=3')

# 距离以 0.1m 为单位；玩家 144km/h=40m/s，对方约 25~36m/s → 每秒接近 40~150（0.1m/s? 实际 4~15 m/s）
ai = [(2530, -58, 187, 0, 0, 0), (2482, -20, 160, 0, 0, 0), (2440, 18, 120, 0, 0, 0),
      (2396, 42, 82, 0, 0, 1), (2352, 55, 44, 0, 0, 0), (2310, 60, 18, 0, 0, 0),
      (2266, 62, -35, 0, 0, 0), (2222, 60, 3120, 0, 0, 0), (2178, 56, 3066, 0, 0, 0),
      (2134, 48, 3012, 0, 0, 0)]
fps = [32, 31, 33, 32, 31, 32, 33, 32, 31, 32]
for i, (r0, l0, r1, k0, k1, k2) in enumerate(ai):
    lines.append('[RACE] ai rel=%d/940/%d lane=%d/-20/6 kind=0/0/0' % (r0, r1, l0))
    lines.append('[RACE] fps=%d min=29 draw_us=%d spi_us=14800 wait_us=9100 bands=18 '
                 'px=31500 spi_err=0 dma=1 presc=2 spd=144 gear=5 thr=1 brk=0 enc=0 '
                 'steer=0 auto=0 col=0 off=0 offn=0 walln=0 lap=1 cp=%d state=3'
                 % (fps[i], 10200 + (i % 3) * 400, (i % 3)))
lines.append('[RACE] cp lap=1 cp=1 t=15200 total=15200')
lines.append('[RACE] ai rel=2090/900/2958 lane=40/-20/6 kind=0/0/0')
lines.append('[RACE] ai rel=2046/880/2904 lane=36/-20/6 kind=0/1/0')
lines.append('[RACE] hit car=1 gap=11 lane=-12 spd=104')
lines.append('[RACE] ai rel=1300/860/2800 lane=0/-20/6 kind=0/1/0')
lines.append('[RACE] lap n=1 time=62300 best=62300 total=62300')
lines.append('[RACE] fps=32 min=29 draw_us=11000 spi_us=14900 wait_us=9000 bands=19 '
             'px=32200 spi_err=0 dma=1 presc=2 spd=118 gear=4 thr=1 brk=0 enc=2 '
             'steer=16 auto=0 col=1 off=0 offn=1 walln=0 lap=2 cp=0 state=3')

io.open(P, 'w', encoding='utf-8', newline='\r\n').write('\n'.join(lines) + '\n')
print('wrote', P, len(lines), 'lines')
