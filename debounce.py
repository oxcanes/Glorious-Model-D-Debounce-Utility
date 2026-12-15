import hid
import time

VID = 0x258A
PID = 0x0033
TARGET = 2

def get_debounce(mouse):
    for size in [520, 521, 64, 6, 1024]:
        try:
            mouse.send_feature_report([5, 26, 0, 0, 0, 0])
            time.sleep(0.1)
            response = mouse.get_feature_report(5, size)
            if len(response) >= 3 and response[:2] == [5, 26]:
                return response[2] * 2
        except OSError:
            continue
    raise OSError('No valid HID response')

devices = hid.enumerate(VID, PID)
for d in devices:
    if d['interface_number'] != 1:
        continue
    print('Interface:', d['interface_number'])
    print('Usage page:', hex(d['usage_page']))
    print('Path:', d['path'])
    mouse = hid.device()
    try:
        mouse.open_path(d['path'])
        current = get_debounce(mouse)
        print('Current debounce:', current, 'ms')
        mouse.send_feature_report([5, 26, TARGET // 2, 0, 0, 0])
        time.sleep(0.2)
        actual = get_debounce(mouse)
        print('New debounce:', actual, 'ms')
        if actual == TARGET:
            print('SUCCESS!')
            break
        else:
            print('Setting not applied.')
    except OSError as e:
        print('Failed:', e)
    finally:
        mouse.close()
else:
    print('No compatible HID collection succeeded.')
