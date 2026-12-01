import json, collections
p = r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_netlist.txt'
j = json.load(open(p, encoding='utf-8'))
comps = j['components']
rows = []
designators = {}
for key, c in comps.items():
    props = c['props']
    d = props.get('Designator')
    designators[d] = key
    bom = props.get('Add into BOM')
    name = props.get('DeviceName')
    for num, pi in (c.get('pinInfoMap') or {}).items():
        rows.append((d, num, pi.get('name'), pi.get('net'), bom, name))
print('components:', len(comps))
print('designators:', ' '.join(sorted(designators)))
pin_by = collections.defaultdict(dict)
for d, num, name, net, bom, dev in rows:
    pin_by[d][num] = net
expected = {
    'PB3': ('39', 'LCD_SCK'), 'PB5': ('41', 'LCD_MOSI'), 'PA15': ('38', 'LCD_CS'), 'PB4': ('40', 'LCD_DC'),
    'PB6': ('42', 'LCD_RST'), 'PB7': ('43', 'LCD_BL'), 'PA6': ('16', 'ENC_A'), 'PA7': ('17', 'ENC_B'),
    'PB0': ('18', 'ENC_SW'), 'PB1': ('19', 'BTN_TURN_R'), 'PB2': ('20', 'BTN_TURN_L'), 'PB10': ('21', 'BTN_THROTTLE'),
    'PB14': ('27', 'BTN_BRAKE'), 'PC13': ('2', 'BTN_START'), 'PA8': ('29', 'BTN_MODE'),
    'PB13': ('26', 'I2S_BCLK'), 'PB12': ('25', 'I2S_LRCK'), 'PB15': ('28', 'I2S_DIN'),
    'PA0': ('10', 'LED_R'), 'PA1': ('11', 'LED_G'), 'PA2': ('12', 'LED_B'), 'PA3': ('13', 'BAT_SENSE'),
    'PA11': ('32', 'USB_DM'), 'PA12': ('33', 'USB_DP'), 'NRST': ('7', 'NRST'), 'BOOT0': ('44', 'BOOT0'),
}
ok = bad = 0
for pin, (num, want) in expected.items():
    got = pin_by['U1'].get(num, '<missing>')
    if got == want:
        ok += 1
    else:
        bad += 1
        print(f'MISMATCH U1 pin {num} ({pin}) got={got!r} want={want!r}')
print(f'MCU pin map: ok={ok} bad={bad}')
# nets summary
netmap = collections.defaultdict(list)
for d, num, name, net, bom, dev in rows:
    netmap[net].append(f'{d}:{num}')
print('\n--- nets (non-empty) ---')
for net, pins in sorted(netmap.items()):
    if net == '':
        continue
    print(f'{net:14s} {len(pins):3d}  ' + ' '.join(sorted(pins)))
print('\nGND pins:', len(netmap.get('GND', [])))
# floating pins on U1
print('\n--- U1 pins with no net ---')
for num, net in sorted(pin_by['U1'].items(), key=lambda x: int(x[0]) if x[0].isdigit() else 999):
    if not net:
        print(' U1.' + num)
