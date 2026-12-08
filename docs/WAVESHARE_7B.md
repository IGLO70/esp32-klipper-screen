# Waveshare ESP32-P4-WIFI6-Touch-LCD-7B (ESP32-P4 rev 1.x)

The `lcd7b` build is for the **7B with a 1024 × 600 landscape panel**.
The existing `lcd7` build uses a different 720 × 1280 portrait panel.

## Tested hardware

| Item | Tested configuration |
|---|---|
| Board | Waveshare ESP32-P4-WIFI6-Touch-LCD-7B |
| ESP32-P4 chip revision | **1.3, read directly with esptool** |
| Display / touch | 1024 × 600 EK79007 MIPI-DSI / GT911 |
| Flash / PSRAM | 32 MB / 32 MB, PSRAM at 200 MHz |
| Wi-Fi | Factory ESP32-C6 firmware over 4-bit SDIO |
| Toolchain | ESP-IDF 5.5.5 |

The owner confirmed smooth touch and operation, correct touch alignment,
readable German text and a working German keyboard on 7 December 2026.
The revision above identifies the ESP32-P4 silicon; no PCB revision was inferred.

This profile selects **ESP32-P4 revisions before 3.0**, with minimum 1.0 and
maximum 1.99. Rev. 3.x uses a different silicon configuration and **has not been
hardware-tested here**. Check the chip revision before building or flashing.
Do not use the existing `7in` firmware or web-installer selection for the 7B.

## Build and flash

Activate ESP-IDF 5.5.5 or 5.5.6, then use a separate build directory:

```sh
idf.py -B build_lcd7b -DBOARD=lcd7b build
idf.py -B build_lcd7b -DBOARD=lcd7b merge-bin -o merged.bin
idf.py -B build_lcd7b -DBOARD=lcd7b -p <PORT> flash monitor
```

The merged image is `build_lcd7b/merged.bin`, flashed at offset 0x0.
Normal `idf.py flash` writes individual firmware partitions and preserves NVS.
The dedicated OTA asset is `esp32-klipper-screen-7b-rev1-app.bin`.
The existing partition layout with two 6-MB app slots remains valid on 32-MB flash.

Set up Wi-Fi and add your own Moonraker host in the interface. Use port 7125
for direct Moonraker access, or port 80 when an HTTP reverse proxy serves it.
No printer address, credentials or printer-specific bootstrap is included.
Choose English or German under Settings → Display → Language.

## Board differences

- BSP `waveshare/esp32_p4_wifi6_touch_lcd_7b` is pinned to 3.0.1, compatible
  with the project's modified LVGL adapter 0.6.4 and LVGL 9.5.0. BSP 3.0.2
  requires adapter >=0.8.
- Native landscape geometry, RGB565 and three framebuffers. The normal
  landscape mounting uses the manufacturer's 180-degree display rotation.
- The tested GT911 needs an additional native 180-degree axis correction.
  This is composed with display rotation before the optional axis swap;
  normal landscape uses swap=0, mirror_x=0, mirror_y=0.
- Backlight is GPIO32, initialized by `bsp_display_new()`; it is not initialized
  a second time by the application.
- SDIO: CLK18, CMD19, D0–D3 on GPIO14–17, C6 reset on GPIO54.
- The original board family's GPIO20/GPIO26 battery assumptions do not apply.
  Battery polling, power-off checks and battery controls are disabled on 7B.
- Partial draw-buffer allocation honors `profile.use_psram`. A 1024 × 240
  RGB565 buffer cannot fit in internal SRAM; it now uses the requested PSRAM
  without falling back to the generic allocation path.

## Validation and limits

The complete local build, image creation and flashing passed; esptool verified
written data hashes. Boot confirmed PSRAM memory-test success, panel geometry,
GT911 detection and the C6 link. Moonraker status polling showed a completed
print at 100%, two heaters and a camera. No printer commands were executed
as part of those initial automated checks.

English/German switching and language persistence across reboots passed on the
board. Screenshots of Home, Display settings and printer status were inspected;
German captions wrap within narrow controls. Translation and keyboard checks
are documented in [LOCALIZATION.md](LOCALIZATION.md).

Touch/display coordinate round trips were checked mathematically for all four
orientations. Physical touch validation was performed in normal landscape only.
On the Wi-Fi page, `fbcheck` reported 1,612 differing pixels out of 614,400
(0.26%); its cause was not established. The existing project documents snapshot
differences on live pages. This is not claimed as a pixel-exact framebuffer pass.
The other boards were not hardware-tested in this change.

References: [Waveshare examples](https://github.com/waveshareteam/ESP32-P4-WIFI6-Touch-LCD-7B),
[BSP 3.0.1](https://components.espressif.com/components/waveshare/esp32_p4_wifi6_touch_lcd_7b/versions/3.0.1).

## Layer fallback and printer lighting

Klipper's explicit `print_stats.info` layer counters take priority. For files
without those counters, the status page estimates the current layer while
printing from G-code Z and Moonraker's `first_layer_height` / `layer_height`
metadata. A `~` marks the estimate. It excludes bed compensation and babystepping;
Z-hop and variable layer heights can affect accuracy. Pausing retains the last
known layer, and missing metadata leaves the layer unknown. The total comes from
Klipper or the file's `layer_count` metadata.

Tune now has a lighting switch for a configurable `output_pin LED`. The display
polls its actual state and sends `SET_PIN` asynchronously, honoring PWM `scale`.
The control is disabled offline or when its state is unknown. Unrelated output
pins, including probe reset and beeper outputs, are not offered as lighting.
Other output names and `led` / `neopixel` devices are outside this control's scope.

On 8 December 2026, the layer fallback and switch were checked on the same
revision-1.3 panel during an active print. The screen showed successive estimates
of 8/57 and 9/57, matching G-code Z and the file metadata. Touch input toggled the
LED output from 0 to 1 and back to 0; Moonraker confirmed both changes, the original
state was restored and the print continued. This verifies command/state handling,
not a physical observation of the lamp. The Status, Tune and Extrude pages were
inspected in German at 1024 x 600. Only lighting commands were sent during these
additional checks; no motion, heater or print-control commands were tested.
