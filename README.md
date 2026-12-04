# KBM-Pad: play Xbox with keyboard and mouse (free, no adapter)

**KBM-Pad lets you play any game on your Xbox Series X|S or Xbox One with a keyboard and mouse plugged into your Windows PC.** No XIM, Cronus or Titan adapter and no paid software. It turns your keyboard and mouse into a virtual Xbox controller, and the free Xbox app (Remote Play) sends it to your console.

It was made for GTA on Xbox, which has no keyboard and mouse support, and the default keys copy GTA V on PC. Every key can be changed in a text file, so it works for any controller game.

[**Download KBM-Pad.zip**](https://github.com/erfanulfarhan/xbox-keyboard-mouse/releases/latest) (Windows 10/11, 64-bit)

## How it works

```
Xbox ──HDMI──► capture card ──USB──► PC screen          (the picture, low delay)
Xbox ◄──home network── Xbox app Remote Play ◄── KBM-Pad ◄── keyboard + mouse
```

- **Picture:** a capture card on your PC (OBS, Veyra or any viewer). No capture card? Then watch the Remote Play picture itself; it just has more delay.
- **Controls:** KBM-Pad plugs in a virtual Xbox 360 controller using the ViGEmBus driver. The Xbox app thinks it is a real controller and sends it to your console over Remote Play.
- **Mouse to stick:** mouse speed becomes right stick position, pushed past the game's dead zone so small movements register. There's a one-key dead zone calibration and live sensitivity keys.

## Setup (once)

1. Install the **ViGEmBus** driver from its [official release page](https://github.com/nefarius/ViGEmBus/releases) and restart if asked.
2. On the Xbox: **Settings > Devices & connections > Remote features > Enable remote features**, and **Settings > General > Power options > Sleep**.
3. Install the **Xbox app** from the Microsoft Store on your PC and sign in with the same account as the console.
4. Put the PC and the Xbox on the same router. A cable on both is best.

## Every time you play (order matters)

1. **Start KBM-Pad.exe first.** The Xbox app only uses controllers that are already connected when Remote Play starts.
2. In the Xbox app, connect **Remote Play** to your console.
3. Open your capture card viewer. Windowed or borderless, not exclusive full screen.
4. **First time only:** assign the keyboard to your profile. Turn your real controller off (hold its Xbox button for 6 s), press **F8**, then **Shift** (A) and choose your profile if asked. Or press **Home** (Xbox button) and switch profile from the guide.
5. Mouse over the game picture, press **F8**. Mouse on. Press F8 again to get your cursor back.
6. Press **F7** once to calibrate: the camera stick pushes slowly by itself; press F7 again the moment the camera starts to turn.

## Default keys (GTA V PC style)

| On foot | | In a vehicle | |
|---|---|---|---|
| WASD | move | Left click / right click | gas / brake |
| Mouse | look and aim | A / D | steer |
| Left click | shoot (RT) | Space | handbrake |
| Right click | aim (LT) | Caps Lock | switch W/S to gas/brake |
| Shift | sprint (A) | H | lights |
| Space | jump (X) | E | horn |
| R | reload (B) | | |
| F | enter/exit vehicle (Y) | | |
| Q | cover (RB) | | |
| Tab | weapon wheel (LB) | | |
| Left Ctrl / C | crouch / look behind | | |
| Arrows, T, G, Z, E | d-pad | | |
| M / P / Home | map / pause / Xbox button | | |
| Hold Left Alt | walk | | |

KBM-Pad keys: **F8** mouse on/off, **F7** calibrate dead zone, **F5/F6** mouse speed, **F3/F4** dead zone, **Caps Lock** walk/drive keys, **F10** reload settings.

## Change anything

Open `kbm-pad.ini` next to the exe with Notepad. Every key and the mouse feel are listed with notes. Save and press **F10** in game.

```ini
r = b            # one key, one button
q = lb + rb      # one key, several buttons
mouse3 = none    # unbind
```

Controller names: `a b x y lb rb lt rt ls rs view menu guide dup ddown dleft dright` and `ls_up ls_down ls_left ls_right rs_up rs_down rs_left rs_right`.

## Delay tips

- Capture at **1080p 60 fps**, not 30. Turn off frame generation and denoise in your viewer.
- Set the Xbox to output 1080p 60 Hz when using a 1080p capture card.
- Wire the Xbox and the PC to the router.
- In the game: high look sensitivity, look acceleration off if the game has it, free aim.

A stick sets turning speed, not position, so a game's maximum turn speed still applies. KBM-Pad gets close to a real mouse but very fast flicks are limited by the game.

## Troubleshooting

| Problem | Fix |
|---|---|
| "ViGEmBus driver not found" | Install ViGEmBus (setup step 1), restart. |
| Xbox guide opens with Home but the game ignores you | Controller not assigned to your profile: see step 4 above. |
| Nothing reaches the Xbox at all | Start KBM-Pad **before** connecting Remote Play, then reconnect. |
| Game ignores input while you look at the capture picture | Keep `focus_window = Xbox` in the ini; F8 makes the Xbox app active in the background. With one monitor, set `on_top_window` to your viewer's title so it stays in front. |
| Small mouse moves do nothing / camera jumps | Press F7 to calibrate, or F3/F4. |
| Windows SmartScreen warning | The exe is not code-signed. Click More info > Run anyway, or build it yourself (below). |

## Fair play

Use it for single-player or where the game allows it. Some online games and their terms forbid keyboard and mouse adapters on console and may ban accounts that use them. GTA Online is one of them.

## Build it yourself

GitHub Actions builds every release from this source ([workflow](.github/workflows/build.yml)). To build locally on Windows with Python 3.13: `powershell -ExecutionPolicy Bypass -File build.ps1`. The zip appears in `dist\`.

## Credits

[ViGEmBus / ViGEmClient](https://github.com/nefarius/ViGEmBus) by Nefarius for the virtual controller. Not affiliated with Microsoft or Xbox.

MIT licence.
