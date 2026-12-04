import math
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kbm_pad as k

cfg = k.Config(k.DEFAULT_INI)
foot, drive = cfg.binds['foot'], cfg.binds['drive']

# on foot: W moves, left click shoots
b, lt, rt, lx, ly, rx, ry = k.compose(foot, {'w', 'mouse1'})
assert (ly, rt, lt) == (1, 255, 0), (ly, rt, lt)
# diagonal stays on the unit circle
_, _, _, lx, ly, _, _ = k.compose(foot, {'w', 'd'})
assert abs(math.hypot(lx, ly) - 1) < 1e-9
# walking scales the stick
_, _, _, lx, ly, _, _ = k.compose(foot, {'w'}, walk=True, walk_amount=0.45)
assert abs(ly - 0.45) < 1e-9
# driving: W is gas, not stick; A still steers; Space is handbrake
b, lt, rt, lx, ly, _, _ = k.compose(drive, {'w', 'a', 'space'})
assert (rt, ly, lx) == (255, 0, -1), (rt, ly, lx)
assert b & k.BUTTON['rb'] and not b & k.BUTTON['x']
# buttons
b, *_ = k.compose(foot, {'shift', 'space', 'f'})
assert b == k.BUTTON['a'] | k.BUTTON['x'] | k.BUTTON['y']
# hotkeys and toggles parsed
assert cfg.toggle_key == 'f8' and cfg.drive_toggle_with == [] and cfg.drive_key == 'capslock' and cfg.walk_key == 'lalt'
assert cfg.curve == 1.0 and cfg.smoothing_ms == 16 and cfg.tune['sensitivity_up'] == 'f6' and 'f3' in cfg.keys
# mouse buttons are the same on foot and in a car (RT/LT = shoot/aim = gas/brake)
assert drive['mouse1'] == ['rt'] and drive['mouse2'] == ['lt'] and foot['home'] == ['guide']
assert 'wheelup' not in cfg.keys and 'f8' in cfg.keys
# editing: multi-target, none, bad names
c2 = k.Config(k.DEFAULT_INI.replace('q = rb', 'q = lb + rb').replace('h = dright', 'mouse1 = none'))
b, *_ = k.compose(c2.binds['foot'], {'q'})
assert b == k.BUTTON['lb'] | k.BUTTON['rb']
assert 'mouse1' not in c2.binds['drive']
for bad in ('q = rb', 'shift = a'):
    try:
        k.Config(k.DEFAULT_INI.replace(bad, bad.replace('= ', '= zz')))
        raise AssertionError('bad name accepted')
    except ValueError:
        pass
try:
    k.Config(k.DEFAULT_INI.replace('\nr = b', '\nzzz = b'))
    raise AssertionError('bad key accepted')
except ValueError:
    pass

# mouse: at rest centred; small move lifts past dead zone; fast move saturates
s = k.MouseStick(cfg)
assert s.step(0, 0, 0.004) == (0.0, 0.0)
s.reset()
for _ in range(20):
    x, y = s.step(2, 0, 0.004)  # 500 counts/s
assert cfg.dead_zone < x < 1 and y == 0, x
s.reset()
for _ in range(20):
    x, y = s.step(40, 0, 0.004)  # 10000 counts/s
assert abs(x - 1) < 1e-6
s.reset()
for _ in range(20):
    x, y = s.step(0, 10, 0.004)  # mouse down -> stick down (negative y)
assert y < 0
for _ in range(60):
    x, y = s.step(0, 0, 0.004)  # stops: back to centre
assert (x, y) == (0.0, 0.0)
assert k.to_short(1.5) == 32767 and k.to_short(-1) == -32767
print('logic tests OK')
