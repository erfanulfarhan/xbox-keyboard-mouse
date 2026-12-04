"""KBM-Pad: play your Xbox with keyboard and mouse from a Windows PC.

Turns keyboard + mouse into a virtual Xbox 360 controller (ViGEmBus) that the
Xbox app's Remote Play sends to your console. Keys and mouse feel live in
kbm-pad.ini next to the exe. MIT licence, https://github.com/erfanulfarhan/xbox-keyboard-mouse
"""
import collections
import configparser
import math
import os
import re
import sys
import time

VERSION = '1.2'

# ---------------------------------------------------------------- key names
VK = {
    'space': 0x20, 'shift': 0x10, 'lshift': 0xA0, 'rshift': 0xA1,
    'ctrl': 0x11, 'lctrl': 0xA2, 'rctrl': 0xA3, 'alt': 0x12, 'lalt': 0xA4, 'ralt': 0xA5,
    'tab': 0x09, 'capslock': 0x14, 'esc': 0x1B, 'enter': 0x0D, 'backspace': 0x08,
    'up': 0x26, 'down': 0x28, 'left': 0x25, 'right': 0x27,
    'insert': 0x2D, 'delete': 0x2E, 'home': 0x24, 'end': 0x23, 'pageup': 0x21, 'pagedown': 0x22,
    'mouse1': 0x01, 'mouse2': 0x02, 'mouse3': 0x04, 'mouse4': 0x05, 'mouse5': 0x06,
    'backquote': 0xC0, 'minus': 0xBD, 'equals': 0xBB, 'comma': 0xBC, 'period': 0xBE,
    'slash': 0xBF, 'semicolon': 0xBA, 'quote': 0xDE, 'lbracket': 0xDB, 'rbracket': 0xDD,
    'backslash': 0xDC,
}
for _c in 'abcdefghijklmnopqrstuvwxyz0123456789':
    VK[_c] = ord(_c.upper())
for _i in range(1, 13):
    VK['f%d' % _i] = 0x6F + _i
for _i in range(10):
    VK['num%d' % _i] = 0x60 + _i
WHEEL_KEYS = ('wheelup', 'wheeldown')  # come from raw input, not key state

# ---------------------------------------------------------------- pad targets
BUTTON = {
    'dup': 0x0001, 'ddown': 0x0002, 'dleft': 0x0004, 'dright': 0x0008,
    'menu': 0x0010, 'start': 0x0010, 'view': 0x0020, 'back': 0x0020,
    'ls': 0x0040, 'l3': 0x0040, 'rs': 0x0080, 'r3': 0x0080,
    'lb': 0x0100, 'rb': 0x0200, 'guide': 0x0400,
    'a': 0x1000, 'b': 0x2000, 'x': 0x4000, 'y': 0x8000,
}
STICK = ('ls_up', 'ls_down', 'ls_left', 'ls_right', 'rs_up', 'rs_down', 'rs_left', 'rs_right')
TRIGGER = ('lt', 'rt')
TARGETS = set(BUTTON) | set(STICK) | set(TRIGGER)

DEFAULT_INI = r"""# KBM-Pad settings. Edit, save, then press F10 in game (or restart KBM-Pad).
# Lines starting with # are notes. Key names: a-z, 0-9, f1-f12, space, shift, lshift,
# ctrl, lctrl, alt, lalt, tab, capslock, enter, backspace, up, down, left, right,
# mouse1 (left click), mouse2 (right click), mouse3 (wheel click), mouse4, mouse5,
# wheelup, wheeldown, num0-num9, backquote, minus, equals, comma, period, slash.
# Controller names: a b x y lb rb lt rt ls rs (stick clicks) view menu dup ddown dleft
# dright, ls_up ls_down ls_left ls_right (left stick), rs_up rs_down rs_left rs_right.
# One key can press several: e.g.  q = lb + rb      Use "none" to unbind.

[settings]
# Mouse look speed. Higher = turns faster for the same hand movement.
sensitivity = 0.35
# Up/down speed compared to left/right (1.0 = same).
vertical = 1.0
invert_y = no
# Game's stick dead zone. Best set with F7 (calibrate) in game. By hand: raise it
# if small mouse moves do nothing, lower it if the camera jumps when you start moving.
dead_zone = 0.22
# Below 1.0 makes small mouse moves stronger, above 1.0 makes them finer.
curve = 1.0
# Averages mouse speed over this many ms. The game runs at 30 fps (33 ms a frame),
# so up to ~16 is smooth without feeling late. 0 = rawest.
smoothing_ms = 16
# Extra push when a mouse move starts, to cancel the camera's slow start
# (controller cameras speed up gradually). 0 = off, 1.0 = double for a moment.
start_boost = 0.5
start_boost_ms = 150
# Hold this to walk instead of jog, and how far the stick goes while held.
walk_key = lalt
walk_amount = 0.45
# Hotkeys (keep them off your game keys).
toggle_key = f8
reload_key = f10
# Switches W/S between walking and gas/brake (the [driving] keys below).
# You can always drive with the mouse: left click = gas, right click = brake.
drive_key = capslock
# Keys that ALSO flip walking/driving when pressed, e.g. f. Empty = only drive_key.
drive_toggle_with =
# Change mouse speed and dead zone while playing; saved here automatically.
sensitivity_down = f5
sensitivity_up = f6
dead_zone_down = f3
dead_zone_up = f4
# Finds the game's exact dead zone: press it (mouse on), the camera stick pushes
# slowly by itself; press it again the moment the camera starts to turn.
calibrate_key = f7
# The Xbox app only takes controls while its window is the active one, so the
# toggle key makes the window with this in its title active. Empty = do nothing.
focus_window = Xbox
# Part of your capture card viewer's window title (e.g. Veyra, or Projector for an
# OBS projector). While the mouse is on, KBM-Pad keeps that window on top, so you
# see the capture picture, not the Xbox app. Empty = do nothing.
on_top_window =
beeps = yes
# Start with the mouse captured (no need to press the toggle key).
start_on = no

[on_foot]
w = ls_up
s = ls_down
a = ls_left
d = ls_right
mouse1 = rt
mouse2 = lt
shift = a
space = x
r = b
q = rb
f = y
tab = lb
lctrl = ls
c = rs
e = dright
up = dup
down = ddown
left = dleft
right = dright
t = dup
g = dleft
z = ddown
m = view
p = menu
home = guide
# wheelup = dup
# wheeldown = ddown

[driving]
# Used after pressing drive_key (Caps Lock). Only keys that differ from on foot.
w = rt
s = lt
space = rb
h = dright
e = ls
"""


# ---------------------------------------------------------------- config
class Config:
    def __init__(self, text):
        cp = configparser.ConfigParser(inline_comment_prefixes=('#',), interpolation=None,
                                       delimiters=('=',))
        cp.read_string(text)
        s = cp['settings'] if cp.has_section('settings') else {}

        def num(k, d):
            try:
                return float(s.get(k, d))
            except ValueError:
                raise ValueError('settings: %s must be a number' % k)

        def yes(k, d):
            return str(s.get(k, d)).strip().lower() in ('1', 'yes', 'true', 'on')

        self.sensitivity = num('sensitivity', 0.35)
        self.vertical = num('vertical', 1.0)
        self.invert_y = yes('invert_y', 'no')
        self.dead_zone = min(0.9, max(0.0, num('dead_zone', 0.22)))
        self.curve = max(0.1, num('curve', 0.85))
        self.smoothing_ms = max(0.0, num('smoothing_ms', 16))
        self.start_boost = max(0.0, num('start_boost', 0.5))
        self.start_boost_ms = max(0.0, num('start_boost_ms', 150))
        self.calibrate_key = self._key(s.get('calibrate_key', 'f7'), 'calibrate_key', allow_none=True)
        self.walk_amount = min(1.0, max(0.05, num('walk_amount', 0.45)))
        self.beeps = yes('beeps', 'yes')
        self.start_on = yes('start_on', 'no')
        self.focus_window = str(s.get('focus_window', '')).strip()
        self.on_top_window = str(s.get('on_top_window', '')).strip()
        self.walk_key = self._key(s.get('walk_key', 'lalt'), 'walk_key', allow_none=True)
        self.toggle_key = self._key(s.get('toggle_key', 'f8'), 'toggle_key')
        self.drive_key = self._key(s.get('drive_key', 'capslock'), 'drive_key')
        self.tune = {name: self._key(s.get(name, d), name, allow_none=True) for name, d in (
            ('sensitivity_down', 'f5'), ('sensitivity_up', 'f6'),
            ('dead_zone_down', 'f3'), ('dead_zone_up', 'f4'))}
        self.reload_key = self._key(s.get('reload_key', 'f10'), 'reload_key')
        self.drive_toggle_with = [self._key(k, 'drive_toggle_with')
                                  for k in str(s.get('drive_toggle_with', '')).replace(',', ' ').split()]
        foot = self._binds(cp, 'on_foot', {})
        self.binds = {'foot': foot, 'drive': self._binds(cp, 'driving', foot)}
        keys = set()
        for b in self.binds.values():
            keys.update(b)
        keys.update(k for k in (self.walk_key, self.toggle_key, self.drive_key, self.reload_key) if k)
        keys.update(self.drive_toggle_with)
        keys.update(k for k in self.tune.values() if k)
        if self.calibrate_key:
            keys.add(self.calibrate_key)
        self.keys = sorted(k for k in keys if k not in WHEEL_KEYS)

    @staticmethod
    def _key(name, where, allow_none=False):
        n = str(name).strip().lower()
        if allow_none and n in ('', 'none'):
            return None
        if n not in VK and n not in WHEEL_KEYS:
            raise ValueError('%s: unknown key "%s"' % (where, name))
        return n

    def _binds(self, cp, section, base):
        out = dict(base)
        if not cp.has_section(section):
            return out
        for key, val in cp[section].items():
            k = self._key(key, '[%s]' % section)
            parts = [p.strip().lower() for p in val.replace(',', '+').split('+') if p.strip()]
            if parts == ['none'] or not parts:
                out.pop(k, None)
                continue
            for p in parts:
                if p not in TARGETS:
                    raise ValueError('[%s] %s: unknown controller name "%s"' % (section, key, p))
            out[k] = parts
        return out


# ---------------------------------------------------------------- mapping
def compose(binds, held, walk=False, walk_amount=0.45):
    """held keys -> (buttons, lt, rt, lx, ly, rx_digital, ry_digital) with sticks in -1..1."""
    buttons = 0
    lt = rt = 0
    d = dict.fromkeys(STICK, 0)
    for key in held:
        for t in binds.get(key, ()):
            if t in BUTTON:
                buttons |= BUTTON[t]
            elif t == 'lt':
                lt = 255
            elif t == 'rt':
                rt = 255
            else:
                d[t] = 1
    lx, ly = d['ls_right'] - d['ls_left'], d['ls_up'] - d['ls_down']
    rx, ry = d['rs_right'] - d['rs_left'], d['rs_up'] - d['rs_down']
    m = math.hypot(lx, ly)
    if m > 1:
        lx, ly = lx / m, ly / m
    if walk:
        lx, ly = lx * walk_amount, ly * walk_amount
    return buttons, lt, rt, lx, ly, rx, ry


class MouseStick:
    """Mouse counts -> right stick, lifted past the game's dead zone.

    Speed is averaged over a short window (smoothing_ms), so slow moves give a steady
    stick instead of flicking between rest and pushed. For the first start_boost_ms of
    each move the stick is pushed harder, to cancel the camera's own slow start."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.reset()

    def reset(self):
        self.t = 0.0
        self.hist = collections.deque()
        self.moving_since = None

    def step(self, dx, dy, dt):
        c = self.cfg
        dt = max(dt, 0.0005)
        self.t += dt
        self.hist.append((self.t, dt, dx, dy))
        win = c.smoothing_ms / 1000.0
        while len(self.hist) > 1 and self.t - self.hist[0][0] >= win:
            self.hist.popleft()
        span = sum(h[1] for h in self.hist)
        vx = sum(h[2] for h in self.hist) / span  # counts per second
        vy = sum(h[3] for h in self.hist) / span
        sx = vx * c.sensitivity / 1000.0
        sy = -vy * c.sensitivity * c.vertical / 1000.0
        if c.invert_y:
            sy = -sy
        m = math.hypot(sx, sy)
        if m < 0.02:  # mouse at rest: centre the stick
            self.moving_since = None
            return 0.0, 0.0
        if self.moving_since is None:
            self.moving_since = self.t
        boost = 1.0
        if c.start_boost > 0 and c.start_boost_ms > 0:
            left = 1 - (self.t - self.moving_since) * 1000.0 / c.start_boost_ms
            if left > 0:
                boost += c.start_boost * left
        out = min(1.0, m * boost) ** c.curve
        out = c.dead_zone + (1 - c.dead_zone) * out
        return sx / m * out, sy / m * out


def to_short(v):
    return int(max(-32767, min(32767, round(v * 32767))))


# ---------------------------------------------------------------- Windows parts
if os.name == 'nt':
    import ctypes
    import ctypes.wintypes as wt

    user32 = ctypes.WinDLL('user32', use_last_error=True)
    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    LRESULT = ctypes.c_ssize_t
    # 64-bit handle: the default int return would cut it to 32 bits and break the hook
    kernel32.GetModuleHandleW.restype = wt.HMODULE
    kernel32.GetModuleHandleW.argtypes = [wt.LPCWSTR]
    WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM)
    user32.DefWindowProcW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
    user32.DefWindowProcW.restype = LRESULT
    user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
    user32.GetAsyncKeyState.restype = ctypes.c_short
    user32.GetRawInputData.argtypes = [ctypes.c_void_p, wt.UINT, ctypes.c_void_p,
                                       ctypes.POINTER(wt.UINT), wt.UINT]
    user32.GetRawInputData.restype = wt.UINT
    user32.CreateWindowExW.restype = wt.HWND
    user32.CreateWindowExW.argtypes = [wt.DWORD, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD, ctypes.c_int,
                                       ctypes.c_int, ctypes.c_int, ctypes.c_int, wt.HWND,
                                       wt.HMENU, wt.HINSTANCE, wt.LPVOID]
    user32.PeekMessageW.argtypes = [ctypes.POINTER(wt.MSG), wt.HWND, wt.UINT, wt.UINT, wt.UINT]
    user32.DispatchMessageW.argtypes = [ctypes.POINTER(wt.MSG)]
    user32.ClipCursor.argtypes = [ctypes.c_void_p]

    class WNDCLASSW(ctypes.Structure):
        _fields_ = [('style', wt.UINT), ('lpfnWndProc', WNDPROC), ('cbClsExtra', ctypes.c_int),
                    ('cbWndExtra', ctypes.c_int), ('hInstance', wt.HINSTANCE), ('hIcon', wt.HICON),
                    ('hCursor', wt.HANDLE), ('hbrBackground', wt.HBRUSH),
                    ('lpszMenuName', wt.LPCWSTR), ('lpszClassName', wt.LPCWSTR)]

    class RAWINPUTDEVICE(ctypes.Structure):
        _fields_ = [('usUsagePage', wt.USHORT), ('usUsage', wt.USHORT),
                    ('dwFlags', wt.DWORD), ('hwndTarget', wt.HWND)]

    class RAWINPUTHEADER(ctypes.Structure):
        _fields_ = [('dwType', wt.DWORD), ('dwSize', wt.DWORD),
                    ('hDevice', wt.HANDLE), ('wParam', wt.WPARAM)]

    class RAWMOUSE(ctypes.Structure):
        _fields_ = [('usFlags', wt.USHORT), ('usButtonFlags', wt.USHORT),
                    ('usButtonData', ctypes.c_short), ('ulRawButtons', wt.ULONG),
                    ('lLastX', wt.LONG), ('lLastY', wt.LONG), ('ulExtraInformation', wt.ULONG)]

    class RAWINPUT(ctypes.Structure):
        _fields_ = [('header', RAWINPUTHEADER), ('mouse', RAWMOUSE)]

    class XUSB_REPORT(ctypes.Structure):
        _fields_ = [('wButtons', wt.USHORT), ('bLeftTrigger', ctypes.c_ubyte),
                    ('bRightTrigger', ctypes.c_ubyte), ('sThumbLX', ctypes.c_short),
                    ('sThumbLY', ctypes.c_short), ('sThumbRX', ctypes.c_short),
                    ('sThumbRY', ctypes.c_short)]

    class XINPUT_STATE(ctypes.Structure):
        _fields_ = [('dwPacketNumber', wt.DWORD), ('Gamepad', XUSB_REPORT)]

    WM_INPUT = 0x00FF
    RID_INPUT = 0x10000003
    RIDEV_INPUTSINK = 0x00000100
    RIM_TYPEMOUSE = 0
    RI_MOUSE_WHEEL = 0x0400
    MOUSE_MOVE_ABSOLUTE = 0x01

    class Pad:
        OK = 0x20000000

        def __init__(self, dll_path):
            if not os.path.exists(dll_path):
                raise RuntimeError('ViGEmClient.dll is missing next to KBM-Pad')
            d = self.d = ctypes.CDLL(dll_path)
            d.vigem_alloc.restype = ctypes.c_void_p
            d.vigem_connect.argtypes = [ctypes.c_void_p]
            d.vigem_connect.restype = ctypes.c_uint
            d.vigem_target_x360_alloc.restype = ctypes.c_void_p
            d.vigem_target_add.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
            d.vigem_target_add.restype = ctypes.c_uint
            d.vigem_target_x360_update.argtypes = [ctypes.c_void_p, ctypes.c_void_p, XUSB_REPORT]
            d.vigem_target_x360_update.restype = ctypes.c_uint
            d.vigem_target_remove.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
            d.vigem_target_free.argtypes = [ctypes.c_void_p]
            d.vigem_disconnect.argtypes = [ctypes.c_void_p]
            d.vigem_free.argtypes = [ctypes.c_void_p]
            self.client = d.vigem_alloc()
            err = d.vigem_connect(self.client)
            if err != self.OK:
                raise RuntimeError('ViGEmBus driver not found (error 0x%X). '
                                   'Run the ViGEmBus setup in this folder, restart, try again.' % err)
            self.target = d.vigem_target_x360_alloc()
            err = d.vigem_target_add(self.client, self.target)
            if err != self.OK:
                raise RuntimeError('could not plug in the virtual controller (error 0x%X)' % err)
            self.last = None

        def send(self, b, lt, rt, lx, ly, rx, ry):
            state = (b, lt, rt, lx, ly, rx, ry)
            if state == self.last:
                return
            self.last = state
            self.d.vigem_target_x360_update(self.client, self.target, XUSB_REPORT(*state))

        def close(self):
            try:
                self.send(0, 0, 0, 0, 0, 0, 0)
                self.d.vigem_target_remove(self.client, self.target)
                self.d.vigem_target_free(self.target)
                self.d.vigem_disconnect(self.client)
                self.d.vigem_free(self.client)
            except Exception:
                pass

    def base_dir():
        if getattr(sys, 'frozen', False):
            return os.path.dirname(sys.executable)
        return os.path.dirname(os.path.abspath(__file__))

    def dll_path():
        for d in (getattr(sys, '_MEIPASS', ''), base_dir()):
            p = os.path.join(d, 'ViGEmClient.dll')
            if d and os.path.exists(p):
                return p
        return os.path.join(base_dir(), 'ViGEmClient.dll')

    def beep(cfg, freq):
        if cfg.beeps:
            try:
                import winsound
                winsound.Beep(freq, 70)
            except Exception:
                pass

    user32.SetWindowPos.argtypes = [wt.HWND, wt.HWND, ctypes.c_int, ctypes.c_int,
                                    ctypes.c_int, ctypes.c_int, wt.UINT]

    def keep_on_top(part, on):
        """Pin the capture card view (e.g. Veyra) above the Xbox app while playing."""
        h = find_window(part)
        if h:
            # HWND_TOPMOST / HWND_NOTOPMOST, without moving, resizing or activating it
            user32.SetWindowPos(h, wt.HWND(-1 if on else -2), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
        return bool(h)

    def bring_to_front(part):
        h = find_window(part)
        if not h:
            return False
        user32.keybd_event(0x12, 0, 0, 0)  # Alt tap lets Windows hand over focus
        user32.keybd_event(0x12, 0, 2, 0)
        user32.SetForegroundWindow(h)
        return True

    def find_window(part):
        part = part.lower()
        found = []
        EnumProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

        def cb(h, _):
            if user32.IsWindowVisible(h):
                n = user32.GetWindowTextLengthW(h)
                if n:
                    buf = ctypes.create_unicode_buffer(n + 1)
                    user32.GetWindowTextW(h, buf, n + 1)
                    if part in buf.value.lower() and 'kbm-pad' not in buf.value.lower():
                        found.append(h)
                        return False
            return True
        user32.EnumWindows(EnumProc(cb), 0)
        return found[0] if found else None

    class RawMouse:
        def __init__(self):
            self.dx = self.dy = 0
            self.wheel = 0
            self._proc = WNDPROC(self._wndproc)
            hinst = kernel32.GetModuleHandleW(None)
            wc = WNDCLASSW(lpfnWndProc=self._proc, hInstance=hinst, lpszClassName='KbmPadRaw')
            user32.RegisterClassW(ctypes.byref(wc))
            self.hwnd = user32.CreateWindowExW(0, 'KbmPadRaw', 'KbmPadRaw', 0, 0, 0, 0, 0,
                                               wt.HWND(-3), None, hinst, None)
            dev = RAWINPUTDEVICE(1, 2, RIDEV_INPUTSINK, self.hwnd)
            if not user32.RegisterRawInputDevices(ctypes.byref(dev), 1, ctypes.sizeof(dev)):
                raise RuntimeError('could not listen to the mouse (error %d)' % ctypes.get_last_error())
            self.buf = RAWINPUT()

        def _wndproc(self, hwnd, msg, wp, lp):
            if msg == WM_INPUT:
                size = wt.UINT(ctypes.sizeof(self.buf))
                got = user32.GetRawInputData(ctypes.c_void_p(lp), RID_INPUT, ctypes.byref(self.buf),
                                             ctypes.byref(size), ctypes.sizeof(RAWINPUTHEADER))
                if got not in (0, 0xFFFFFFFF) and self.buf.header.dwType == RIM_TYPEMOUSE:
                    m = self.buf.mouse
                    if not (m.usFlags & MOUSE_MOVE_ABSOLUTE):
                        self.dx += m.lLastX
                        self.dy += m.lLastY
            return user32.DefWindowProcW(hwnd, msg, wp, lp)

        def pump(self):
            msg = wt.MSG()
            while user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 1):
                user32.TranslateMessage(ctypes.byref(msg))
                user32.DispatchMessageW(ctypes.byref(msg))
            dx, dy = self.dx, self.dy
            self.dx = self.dy = 0
            return dx, dy

    class MSLLHOOKSTRUCT(ctypes.Structure):
        _fields_ = [('pt', wt.POINT), ('mouseData', wt.DWORD), ('flags', wt.DWORD),
                    ('time', wt.DWORD), ('dwExtraInfo', ctypes.c_size_t)]

    HOOKPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, wt.WPARAM, wt.LPARAM)
    user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, wt.HINSTANCE, wt.DWORD]
    user32.SetWindowsHookExW.restype = ctypes.c_void_p
    user32.CallNextHookEx.argtypes = [ctypes.c_void_p, ctypes.c_int, wt.WPARAM, wt.LPARAM]
    user32.CallNextHookEx.restype = LRESULT
    user32.UnhookWindowsHookEx.argtypes = [ctypes.c_void_p]
    user32.MsgWaitForMultipleObjects.argtypes = [wt.DWORD, ctypes.c_void_p, wt.BOOL, wt.DWORD, wt.DWORD]

    class MouseButtons:
        """While the mouse is captured, clicks and wheel go only to KBM-Pad, so no window
        (like the capture card view) gets clicked and steals focus from the Xbox app."""
        DOWN = {0x201: 'mouse1', 0x204: 'mouse2', 0x207: 'mouse3'}
        UP = {0x202: 'mouse1', 0x205: 'mouse2', 0x208: 'mouse3'}

        def __init__(self):
            self.held = set()
            self.wheel = 0
            self.hook = None
            self._proc = HOOKPROC(self._cb)

        def _cb(self, code, wp, lp):
            if code == 0:
                if wp in self.DOWN:
                    self.held.add(self.DOWN[wp])
                    return 1
                if wp in self.UP:
                    self.held.discard(self.UP[wp])
                    return 1
                if wp in (0x20B, 0x20C):  # side buttons
                    info = ctypes.cast(lp, ctypes.POINTER(MSLLHOOKSTRUCT)).contents
                    name = 'mouse4' if (info.mouseData >> 16) == 1 else 'mouse5'
                    (self.held.add if wp == 0x20B else self.held.discard)(name)
                    return 1
                if wp == 0x20A:  # wheel
                    info = ctypes.cast(lp, ctypes.POINTER(MSLLHOOKSTRUCT)).contents
                    delta = ctypes.c_short(info.mouseData >> 16).value
                    self.wheel += 1 if delta > 0 else -1
                    return 1
            return user32.CallNextHookEx(None, code, wp, lp)

        def on(self, enable):
            self.held.clear()
            self.wheel = 0
            if enable and not self.hook:
                self.hook = user32.SetWindowsHookExW(14, self._proc, kernel32.GetModuleHandleW(None), 0)
                if not self.hook:
                    print('  (click capture unavailable, error %d: clicks still work but also reach '
                          'the window under the mouse)' % ctypes.get_last_error())
            elif not enable and self.hook:
                user32.UnhookWindowsHookEx(self.hook)
                self.hook = None

        def take_wheel(self):
            w, self.wheel = self.wheel, 0
            return w

    def lock_cursor(on):
        if not on:
            user32.ClipCursor(None)
            return
        p = wt.POINT()
        user32.GetCursorPos(ctypes.byref(p))
        r = wt.RECT(p.x, p.y, p.x + 1, p.y + 1)
        user32.ClipCursor(ctypes.byref(r))


def load_config(path):
    if not os.path.exists(path):
        with open(path, 'w', encoding='utf-8') as f:
            f.write(DEFAULT_INI)
    with open(path, encoding='utf-8-sig') as f:  # -sig: Notepad/PowerShell may add a BOM
        return Config(f.read())


def save_setting(path, name, value):
    try:
        with open(path, encoding='utf-8-sig') as f:
            text = f.read()
        text, n = re.subn(r'(?m)^%s\s*=.*$' % re.escape(name), '%s = %s' % (name, value), text)
        if n:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(text)
    except OSError:
        pass


def selftest():
    """Plug in the pad, press a pattern, and read it back through XInput."""
    pad = Pad(dll_path())
    time.sleep(1.0)
    xi = ctypes.WinDLL('xinput1_4')
    pad.send(BUTTON['a'] | BUTTON['dup'], 0, 255, 32767, 0, -32767, 16000)
    time.sleep(0.3)
    ok = False
    for i in range(4):
        st = XINPUT_STATE()
        if xi.XInputGetState(i, ctypes.byref(st)) == 0:
            g = st.Gamepad
            seen = (g.wButtons, g.bLeftTrigger, g.bRightTrigger, g.sThumbLX, g.sThumbRX, g.sThumbRY)
            print('slot %d: buttons=0x%04X lt=%d rt=%d lx=%d rx=%d ry=%d' % ((i,) + seen))
            if seen == (0x1001, 0, 255, 32767, -32767, 16000):
                ok = True
    pad.close()
    print('SELFTEST', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


def run():
    ini = os.path.join(base_dir(), 'kbm-pad.ini')
    try:
        cfg = load_config(ini)
    except Exception as e:
        print('Settings file problem: %s' % e)
        input('Fix kbm-pad.ini, then press Enter to close.')
        return 1
    print('KBM-Pad %s  (settings: %s)' % (VERSION, ini))
    try:
        pad = Pad(dll_path())
    except Exception as e:
        print('ERROR: %s' % e)
        input('Press Enter to close.')
        return 1
    mouse = RawMouse()
    clicks = MouseButtons()
    stick = MouseStick(cfg)
    mouse_keys = {'mouse1', 'mouse2', 'mouse3', 'mouse4', 'mouse5'}
    kernel32.SetPriorityClass(kernel32.GetCurrentProcess(), 0x00000080)  # high priority
    ctypes.WinDLL('winmm').timeBeginPeriod(1)  # 1 ms timer so the loop really runs at ~500 Hz

    def cleanup(*_):
        lock_cursor(False)
        clicks.on(False)
        pad.close()
        return False
    HandlerT = ctypes.WINFUNCTYPE(wt.BOOL, wt.DWORD)
    handler = HandlerT(lambda ev: cleanup())
    kernel32.SetConsoleCtrlHandler(handler, True)

    print('Virtual Xbox controller plugged in.')
    print('%s = mouse on/off   %s = W/S walk or drive   %s = reload settings   F5/F6 mouse speed   F3/F4 dead zone'
          % (cfg.toggle_key.upper(), cfg.drive_key.upper(), cfg.reload_key.upper()))
    print('F7 = find the dead zone (calibrate).   Close this window to quit.')
    captured = False
    driving = False
    prev = set()
    pulse = {}  # wheel key -> time it stops being held
    last = time.perf_counter()
    last_clip = 0.0
    calib = None  # time calibration started

    def status():
        print('  %s | %s' % ('MOUSE ON ' if captured else 'MOUSE OFF', 'W/S = GAS/BRAKE' if driving else 'W/S = WALK'))

    def set_capture(on):
        nonlocal captured
        captured = on
        stick.reset()
        if cfg.on_top_window and not keep_on_top(cfg.on_top_window, on) and on:
            print('  (no window with "%s" in its title to keep on top)' % cfg.on_top_window)
        if on and cfg.focus_window:
            if not bring_to_front(cfg.focus_window):
                print('  (no window with "%s" in its title)' % cfg.focus_window)
            time.sleep(0.05)
        lock_cursor(on)
        clicks.on(on)
        beep(cfg, 900 if on else 400)
        status()

    if cfg.start_on:
        set_capture(True)
    else:
        status()
    try:
        while True:
            # wait ~4 ms but wake for input, so the click hook never lags the mouse
            user32.MsgWaitForMultipleObjects(0, None, False, 1, 0x04FF)
            now = time.perf_counter()
            dx, dy = mouse.pump()
            if now - last < 0.0018:
                mouse.dx += dx
                mouse.dy += dy
                continue
            dt, last = now - last, now
            wheel = clicks.take_wheel()
            if captured and clicks.hook:
                held = {k for k in cfg.keys if k not in mouse_keys
                        and user32.GetAsyncKeyState(VK[k]) & 0x8000} | clicks.held
            else:
                held = {k for k in cfg.keys if user32.GetAsyncKeyState(VK[k]) & 0x8000}
            pressed = held - prev
            prev = held
            if cfg.toggle_key in pressed:
                set_capture(not captured)
            if cfg.drive_key in pressed:
                driving = not driving
                beep(cfg, 1200 if driving else 700)
                status()
            if cfg.reload_key in pressed:
                try:
                    cfg = load_config(ini)
                    stick.cfg = cfg
                    print('  settings reloaded')
                    beep(cfg, 1500)
                except Exception as e:
                    print('  settings NOT reloaded: %s' % e)
            if not captured:
                pad.send(0, 0, 0, 0, 0, 0, 0)
                continue
            for name, key in cfg.tune.items():
                if key and key in pressed:
                    if name.startswith('sensitivity'):
                        cfg.sensitivity = round(max(0.02, cfg.sensitivity * (1.1 if name.endswith('up') else 1 / 1.1)), 3)
                        save_setting(ini, 'sensitivity', cfg.sensitivity)
                        print('  sensitivity = %s' % cfg.sensitivity)
                    else:
                        cfg.dead_zone = round(min(0.6, max(0.0, cfg.dead_zone + (0.01 if name.endswith('up') else -0.01))), 2)
                        save_setting(ini, 'dead_zone', cfg.dead_zone)
                        print('  dead_zone = %s' % cfg.dead_zone)
            if cfg.calibrate_key and cfg.calibrate_key in pressed:
                if calib is None:
                    calib = now
                    print('  CALIBRATING: watch the camera, press %s again the moment it starts to turn'
                          % cfg.calibrate_key.upper())
                    beep(cfg, 600)
                else:
                    cfg.dead_zone = round(max(0.0, min(0.6, (now - calib) * 0.03 - 0.01)), 2)
                    save_setting(ini, 'dead_zone', cfg.dead_zone)
                    print('  dead_zone = %s (saved)' % cfg.dead_zone)
                    beep(cfg, 1500)
                    calib = None
            if calib is not None:
                ramp = min(0.6, (now - calib) * 0.03)  # 0.03 per second
                if ramp >= 0.6:
                    print('  calibration stopped: camera never turned?')
                    calib = None
                pad.send(0, 0, 0, 0, 0, to_short(ramp), 0)
                continue
            if pressed & set(cfg.drive_toggle_with):
                driving = not driving
                status()
            if now - last_clip > 0.25:  # Windows drops the clip on focus changes
                lock_cursor(True)
                last_clip = now
            if wheel > 0:
                pulse['wheelup'] = now + 0.06
            elif wheel < 0:
                pulse['wheeldown'] = now + 0.06
            keys = held | {k for k, t in pulse.items() if t > now}
            binds = cfg.binds['drive' if driving else 'foot']
            walk = bool(cfg.walk_key) and cfg.walk_key in held
            b, lt, rt, lx, ly, drx, dry = compose(binds, keys, walk, cfg.walk_amount)
            mx, my = stick.step(dx, dy, dt)
            rx = max(-1.0, min(1.0, mx + drx))
            ry = max(-1.0, min(1.0, my + dry))
            pad.send(b, lt, rt, to_short(lx), to_short(ly), to_short(rx), to_short(ry))
    except KeyboardInterrupt:
        pass
    finally:
        cleanup()
    return 0


if __name__ == '__main__':
    if os.name != 'nt':
        sys.exit('KBM-Pad runs on Windows only.')
    sys.exit(selftest() if '--selftest' in sys.argv else run())
