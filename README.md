# Riptide DX for the TI-99/4A

Race down a coastal highway, dodge the Manta’s side cutters and catch the blue van for twin shots. This 16 KiB cartridge demo runs on the TMS9900 with graphics for both the stock TMS9918A and the F18A.

**[Play in your browser](https://jakeharvey.github.io/riptide-dx/)** · [Download the cartridge and offline player](https://github.com/jakeharvey/riptide-dx/releases/latest)

[![Riptide DX gameplay in daylight and at dusk](docs/gameplay.gif)](https://jakeharvey.github.io/riptide-dx/)

The cartridge detects the video chip at launch. An F18A starts in daylight. Press **T** to switch between daylight and dusk while driving. The stock TMS9918A runs the original Graphics II artwork. Both modes use the TI console scratchpad, 16 KiB VRAM and the standard sound chip. No 32 KiB expansion is required.

## Start a run

- For a quick comparison, open [the online player](https://jakeharvey.github.io/riptide-dx/) or download [RiptideDX.html](https://github.com/jakeharvey/riptide-dx/releases/latest/download/RiptideDX.html) and open it in a desktop browser. Use the three video buttons. Changing video chips reboots the cartridge. Changing the F18A palette preserves the run. The player works offline and starts muted.
- [RIPDX8.bin](https://github.com/jakeharvey/riptide-dx/releases/latest/download/RIPDX8.bin) is a 16 KiB non-inverted 378 cartridge. Keep the 8 suffix. It requires a cartridge or emulator that supports bank switching by writes at >6000 and >6002.
- [RiptideDX.rpk](https://github.com/jakeharvey/riptide-dx/releases/latest/download/RiptideDX.rpk) packages the same ROM with a paged378 layout. A host providing only a stock video chip will show stock graphics. Enable F18A emulation before boot to see ECM3.
- Select RIPTIDE DX on the TI menu. The road demonstration runs until you press a control. Use joystick 1 with Alpha Lock released, or the keyboard.

| Action | TI | Browser player |
| --- | --- | --- |
| Steer | S and D | Left and right arrows or S and D |
| Accelerate or brake | E and X | Up and down arrows or E and X |
| Fire | Space or joystick button | Space or FIRE |
| Switch F18A lighting | T | T or Day and Dusk buttons |
| Pause | — | P |

Hit the red Manta before it draws alongside. Each interception earns 100 points. Its side cutters cost you a heart on contact. On the first interception and every second one thereafter, the weapons van drops back. Line up with the rear chevrons to regain a heart, earn 200 points, and fire twin shots for 480 frames. The bolt in the dashboard turns cyan. After losing three hearts, release fire and press it again to restart.

## Build

From this directory run these commands. Python 3.10+ and the included assembler build the cartridge without third-party Python packages. The optional tests use Node.js 20 or newer.

```sh
python3 build.py
node validate.cjs
node sweep.cjs
node player-test.cjs
```

The build regenerates `art.inc` and `color.inc`, assembles both banks separately, checks the shared entry vectors and writes the ROM, RPK, listings, symbols and player to `build/`. To refresh the hosted player after a build, copy `build/Play Riptide DX.html` to `docs/index.html`. The SHA-256 of the supplied raw ROM is 94d2ca3e58f56e5a2bf3c7d43b930a2ab117cae351d8c7124d8b312015fc7249.

## Renderer

Bank zero contains the game, stock graphics and video-chip probe. The common header starts in bank zero even if the cartridge powers on in bank one. The probe unlocks VR57, checks the upper nibble of status 1 twice and restores status selection. On a stock VDP the extended register writes alias ordinary registers, so the code immediately reinitializes the VDP. Bank one contains the F18A setup, both palettes, patterns and sprite renderer. All game logic runs on the TMS9900.

The F18A uses Graphics I with VR49 set to >33 for ECM3 tiles and sprites. VR29 is zero for 2 KiB spacing between bitplanes. Each tile picks an eight-color group through its name attribute. A sprite can use seven colors and transparency. The program writes 64 RGB444 palette entries through VR47. The water shimmers independently. The dusk palette adds headlight cones, and both palettes use offset shadows below the body sprites. The program keeps VR30 at four sprites per scanline.

| VRAM | F18A | TMS9918A |
| --- | --- | --- |
| >0000–17FF | Three tile bitplanes | Repeated patterns for three bands |
| >1800–1AFF | Name table A | Same |
| >1B00–1B7F | Sprite attributes | Same |
| >1C00–1EFF | Name table B | Same |
| >2000–27FF | Tile attributes | Graphics II colors |
| >2800–37FF | Sprite planes 0 and 1 | Graphics II colors |
| >3800–3FFF | Sprite plane 2 | Sprite patterns |

## Checks and limitations

The frame simulation uses a 50,000-cycle NTSC budget. The test repeatedly toggles T while driving, shooting, docking, taking damage and restarting. Full palette writes are deferred to frames without a road redraw. The busiest active frames ended VRAM writes at 45,772 modeled cycles on F18A and 46,494 on stock. Transitions and boot are excluded from the active-frame timing checks.

The sprite sweep executes the ROM routines over combinations of vehicle, shot, lighting, steering, damage and animation states. It counts complete sprite rectangles, including transparent lines. It found no fifth sprite in 230,529 enhanced or 115,265 stock cases. The player test runs the inline JavaScript with a synthetic canvas and checks the number of distinct RGB values in the active picture. The sampled daylight, dusk and stock images had 52, 51 and 14 colors respectively. Counts vary by frame.

Tests use the program-list entry directly. Physical cartridge boot, physical F18A firmware, MAME startup, and sound fidelity remain unverified. The browser player approximates the sound chip with Web Audio. The JavaScript tests exercise mode switching, input and rendering without a browser UI.

## Credits and references

- [JS99'er](https://github.com/Rasmus-M/Old-Js99er) by Rasmus Moustgaard supplies decoder.js, tms9900.js, tms9918a.js and f18a.js. The CPU module credits Mike Brent's Classic99. The player includes the full readable source and GNU GPL v2 text in player/LICENSE. The F18A module was adapted to remove the external splash image and omit the unused GPU, and to allow headless tests.
- [xdt99](https://github.com/endlos99/xdt99) by Ralph Benzinger supplies xas99.py and xcommon.py. See tools/COPYING.xdt99 for the GNU GPL v3.
- [F18A register and ECM reference](https://github.com/visrealm/pico9918/wiki/F18A-Programmers-Reference) and [F18A development notes](https://forums.atariage.com/topic/207586-f18a-programming-info-and-resources/page/20/).
