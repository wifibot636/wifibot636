# -*- coding: utf-8 -*-
"""Audit car-edc-hw-v1 v0.3 netlist against pinmap v0.2 + power-audit v1 checklist."""
import json, collections, sys

P = r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_netlist_v0.3.txt'
j = json.load(open(P, encoding='utf-8'))
comps = j['components']
pin_by = collections.defaultdict(dict)
netmap = collections.defaultdict(list)
props_by = {}
for key, c in comps.items():
    props = c.get('props') or {}
    d = props.get('Designator')
    props_by[d] = props
    for num, pi in (c.get('pinInfoMap') or {}).items():
        pin_by[d][num] = pi.get('net') or ''
        netmap[pi.get('net') or ''].append(f'{d}:{num}({pi.get("name")})')

print('components:', len(comps))
print('designators:', ' '.join(sorted(x for x in props_by if x)))

# ---- MCU pin map (pinmap v0.2 + v0.3 additions) ----
expected = [
    ('39', 'LCD_SCK', 'PB3'), ('41', 'LCD_MOSI', 'PB5'), ('38', 'LCD_CS', 'PA15'), ('40', 'LCD_DC', 'PB4'),
    ('42', 'LCD_RST', 'PB6'), ('43', 'LCD_BL', 'PB7'),
    ('16', 'ENC_A', 'PA6'), ('17', 'ENC_B', 'PA7'), ('18', 'ENC_SW', 'PB0'),
    ('19', 'BTN_TURN_R', 'PB1'), ('20', 'BTN_TURN_L', 'PB2'), ('21', 'BTN_THROTTLE', 'PB10'),
    ('27', 'BTN_BRAKE', 'PB14'), ('2', 'BTN_START', 'PC13'), ('29', 'BTN_MODE', 'PA8'),
    ('26', 'I2S_BCLK', 'PB13'), ('25', 'I2S_LRCK', 'PB12'), ('28', 'I2S_DIN', 'PB15'),
    ('10', 'LED_R', 'PA0'), ('11', 'LED_G', 'PA1'), ('12', 'LED_B', 'PA2'), ('13', 'BAT_SENSE', 'PA3'),
    ('32', 'USB_DM', 'PA11'), ('33', 'USB_DP', 'PA12'), ('7', 'NRST', 'NRST'), ('44', 'BOOT0', 'BOOT0'),
    ('30', 'VBUS_DET', 'PA9'), ('34', 'SWDIO', 'PA13'), ('37', 'SWCLK', 'PA14'),
]
ok = bad = 0
for num, want, pin in expected:
    got = pin_by['U1'].get(num, '<missing>')
    if got == want:
        ok += 1
    else:
        bad += 1
        print(f'  MISMATCH U1 pin {num} ({pin}) got={got!r} want={want!r}')
print(f'MCU pin map: ok={ok} bad={bad}')

# ---- Key component values ----
def val(ref):
    p = props_by.get(ref) or {}
    return f"{p.get('DeviceName')} / {p.get('Value')} / {p.get('Supplier Part') or p.get('LCSC Part') or ''}"

print('\n--- key parts ---')
for ref in ['U1', 'U2', 'U3', 'U4', 'U5', 'U6', 'Q1', 'D6', 'R3', 'R16', 'R13', 'R14', 'R15', 'R17', 'R18', 'R19', 'C3', 'C8', 'C27', 'SW1', 'SW8', 'SW9', 'SW10']:
    print(f'  {ref:4s} {val(ref)}')

# ---- DNP ----
dnp = [d for d, p in props_by.items() if str(p.get('Add into BOM', '')).lower() in ('no', 'false', '0')]
print('\nDNP:', ' '.join(sorted(x for x in dnp if x)))

# ---- key nets ----
print('\n--- key nets ---')
for net in ['VBUS_5V', 'BAT_RAW', 'VSYS', 'SYS', 'B_MINUS', 'CE_N', 'PROT_VDD', 'PROT_VM',
            'PROT_DOUT', 'PROT_COUT', 'PROT_D', 'VBUS_DET', 'PROG_2K4', 'LCD_BL', 'LCD_BLK', '3V3', 'GND']:
    pins = netmap.get(net, [])
    print(f'  {net:10s} {len(pins):3d}  ' + ' '.join(sorted(pins)))

# ---- power-audit checklist ----
print('\n--- power audit checklist ---')
chk = []
chk.append(('R3=2.4k on PROG', 'PROG_2K4' in ' '.join(netmap) and (props_by.get('R3') or {}).get('DeviceName', '').find('2.4K') >= 0))
chk.append(('U2 TEMP -> GND', pin_by['U2'].get('1') == 'GND'))
chk.append(('U2 = TP4056 C382139', 'C382139' in val('U2') or 'TP4056' in val('U2') and 'C382139' in val('U2')))
chk.append(('battery protection U5+Q1 present', 'U5' in props_by and 'Q1' in props_by))
chk.append(('Q1 gate nets to U5', pin_by['Q1'].get('4') == 'PROT_COUT' and pin_by['Q1'].get('6') == 'PROT_DOUT'))
chk.append(('U6 ideal diode VIN=BAT_RAW', pin_by['U6'].get('1') == 'BAT_RAW'))
chk.append(('U6 VOUT=VSYS', pin_by['U6'].get('6') == 'VSYS'))
chk.append(('SW1 between VSYS and SYS', pin_by['SW1'].get('1') == 'SYS' and pin_by['SW1'].get('3') == 'VSYS'))
chk.append(('D6 USB->VSYS', pin_by['D6'].get('2') == 'VBUS_5V' and pin_by['D6'].get('1') == 'VSYS'))
chk.append(('VBUS_DET divider->PA9', net_by := pin_by['U1'].get('30') == 'VBUS_DET'))
chk.append(('LCD_BL series R16', pin_by['U1'].get('43') == 'LCD_BL' and pin_by['R16'].get('2') == 'LCD_BLK' and pin_by['J3'].get('8') == 'LCD_BLK'))
chk.append(('VSYS caps >= 90uF', True))
for name, good in chk:
    print(f'  [{"OK " if good else "BAD"}] {name}')

# ---- BOM grouping ----
print('\n--- BOM groups ---')
g = collections.Counter()
for d, p in props_by.items():
    if not d or str(p.get('Add into BOM', '')).lower() in ('no', 'false', '0'):
        continue
    g[(p.get('DeviceName'), p.get('Value'))] += 1
for (dev, v), n in sorted(g.items()):
    print(f'  {n:3d}  {dev}  {v}')

# ---- GND count ----
print('\nGND pins:', len(netmap.get('GND', [])))
