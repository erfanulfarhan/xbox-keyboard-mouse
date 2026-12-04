KBM-Pad: play your Xbox with keyboard and mouse
================================================
https://github.com/erfanulfarhan/xbox-keyboard-mouse

Your capture card shows the picture like always. The Xbox app on this PC
(Remote Play) carries the controls to the Xbox. KBM-Pad turns your keyboard and
mouse into an Xbox controller that the Xbox app thinks is real.

Single-player or where the game allows it. Some online games (GTA Online
included) forbid keyboard/mouse adapters on console and can ban the account.


ONE-TIME SETUP
--------------
1. Install the ViGEmBus driver: https://github.com/nefarius/ViGEmBus/releases
   (download the .exe from the newest release, run it, restart if it asks).
2. On the Xbox: Settings > Devices & connections > Remote features, tick
   "Enable remote features". Then Settings > General > Power options: Sleep.
3. Put the Xbox and this PC on the same router (a cable on both is best).
4. Install the Xbox app from the Microsoft Store and sign in with the SAME
   account as the Xbox.


EVERY TIME YOU PLAY (the order matters)
-------------------
1. Double-click KBM-Pad.exe FIRST. If Windows says "Windows protected your PC",
   click More info > Run anyway. The Xbox app only sees a controller that is
   already plugged in when Remote Play connects.
2. Xbox app: click the console icon at the top (or your profile > Remote Play)
   and connect to your Xbox. With two monitors, keep the Xbox app on the other
   one. Mute it (Volume mixer) so you only hear the capture card sound.
3. Open your capture card viewer (OBS, Veyra...). Windowed or borderless
   (maximised), not exclusive full screen.
4. FIRST TIME ONLY: the Xbox must assign the keyboard to your profile. Turn off
   your real controller (hold its Xbox button 6 s), press F8, then Shift (= A)
   and pick your profile if the Xbox asks. Or press Home (= Xbox button) and
   switch the profile at the top left of the guide.
5. Put the mouse over the game picture and press F8. You hear a beep: the mouse
   is now the camera and the Xbox app becomes the active window. Press F8
   again to get your mouse back.
6. Press F7 to calibrate the dead zone: the camera stick pushes slowly by
   itself; press F7 again the moment the camera starts to turn. Saved.

With ONE monitor: put part of your viewer's window title after on_top_window =
in kbm-pad.ini (for OBS use a projector window and write Projector), so your
picture stays in front of the Xbox app.


KEYS (like GTA V on PC)
-----------------------
On foot:  WASD move, mouse look, left click shoot, right click aim,
          Shift sprint, Space jump, R reload, Q cover, F get in a vehicle,
          Tab weapon wheel, Left Ctrl crouch, C look behind, E action,
          T or Up phone, arrows = d-pad, M map, P pause, Home = Xbox button,
          hold Left Alt walk.
Driving:  left click gas, right click brake, A D steer, Space handbrake,
          H lights, E horn. Prefer W/S for gas/brake? Press Caps Lock
          (press it again when you get out).

F8      = mouse on/off
F7      = calibrate dead zone
F5/F6   = mouse slower/faster (saved)
F3/F4   = dead zone down/up (saved)
F10     = reload settings after you edit them


CHANGE ANYTHING
---------------
Open kbm-pad.ini with Notepad. Every key and the mouse feel are there with notes.
Save, then press F10 (no restart needed).
- Wrong button in a game: change the line, e.g.  r = b   to   r = x
- Camera overshoots at the start of a flick: lower start_boost (0.3, or 0)
- Want it even more direct: lower smoothing_ms (8)


LESS DELAY
----------
- Capture at 1080p 60 fps, not 30. Turn off frame generation/denoise.
- Xbox: Settings > General > TV & display options: 1080p, 60 Hz.
- In the game: high look sensitivity, look acceleration off, free aim.


IF IT DOES NOT WORK
-------------------
- "ViGEmBus driver not found": do setup step 1, restart the PC.
- Home opens the Xbox guide but the game ignores you: do step 4.
- Nothing reaches the Xbox: close Remote Play, start KBM-Pad, connect again.
- Mouse stuck after closing: press F8, or close KBM-Pad; the mouse comes back.
- Test without the Xbox: open https://hardwaretester.com/gamepad in a browser,
  press F8 and move the mouse; the right stick should move.
