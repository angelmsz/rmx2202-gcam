# RMX2202 GCam — Realme GT 5G Custom Edition

[![Latest Release](https://img.shields.io/github/v/release/angelmsz/rmx2202-gcam?label=Download%20APK)](https://github.com/angelmsz/rmx2202-gcam/releases/latest)

Custom standalone Google Camera build & empirical sensor calibration for the **Realme GT 5G (`RMX2202`, Snapdragon 888 `lahaina`, stock Realme UI 5.0 / Android 14, no root required)**.

Base APK: **AGC 9.2.14 V14.0 (`aweme`)** by BigKaka, pre-configured with an empirical Sony IMX682 noise model, clean minimal Pixel-like UI (modder clutter removed), and out-of-the-box auto-seeding (install and shoot — no manual config loading needed).

> **Download APK:** Go to **[Releases → Latest](https://github.com/angelmsz/rmx2202-gcam/releases/latest)** and download **`RMX2202_GCam_Port.apk`** (`403.30 MB`).

---

## Highlights / Qué incluye

- **1x Main (`Sony IMX682 Qtech`, 4608×3456, f/1.8, No OIS):**
  - Empirical `1/x²`-weighted noise model (`config_pack/rmx2202_imx682.c`) calibrated from real RMX2202 Pro RAW DNGs (`ISO 100–6400`).
  - `Wiener` merge (much faster gallery save than Spatial RGB, zero vertical tile seams, zero gallery glitches).
  - Automatic light-environment detection (`HDR+ auto`: fast ZSL in daylight + Google Auto Night Sight in dark scenes) with uncapped night ISO/exposure for bright, clean low-light shots.
  - Improved low-light autofocus (`Auto Macro Focus` & `Focus Tracking` disabled, 6 s tap-to-focus lock to prevent dark-scene hunting).
  - Rich, natural daylight colors (factory neutral WB — no orange/yellow tint, true brick/foliage tones, deep blue sky) and higher micro-detail than stock and generic GCam.
- **Selfie (`Sony IMX471 Sunny`, 2304×1728, f/2.5, Fixed Focus):**
  - Working true 10–12 frame `HDR+ Enhanced` (`RAW16 + Spatial RGB + Pixel 5 Qualcomm model + Shasta OFF + IMX471 noise model`), crisp micro-detail, zero blown highlights, natural skin tones in indoor/low-light.
  - Misaligned Pixel punch-hole ring animation removed cleanly.
  - Per-channel black level for the front sensor: removes the purple tint in shadows.
- **Smoother shooting:**
  - Early thumbnail from the HDR+ preview, final photo pass moved off the UI thread, no unnecessary full-size decode after each shot, and a softer shutter blink.
- **Clean, minimal UX:**
  - Stripped extra modder clutter from the viewfinder (`AWB`, `Watermark`, `Grayscale`, `LUT`, `Curves`, `ColorMix`, `Aperture`, `Load Configs`) and Settings (`Global`, `Lens Settings`, `Lib Patcher`, `Watermark`, `Custom Files`, `Experimental`, `About/Donate`, `Device Info`).
  - Zero slow GPU post-processing overhead (`0 ms` extra JPEG re-encode), debug log writing disabled, Q97 JPEG.
- **3 Simple Switchable Profiles** (top-right icon):
  1. **`Natural`** *(default)* — Automatic day/indoor/night detection (`ZSL` + `Auto Night Sight`, balanced vibrant colors).
  2. **`Noche`** — Maximum night/low-light cleanliness (`14–20 frames` uncapped HDR+/Night Sight, extra chroma/luma denoise).
  3. **`Rapido`** — Instant ZSL capture (`~0.5 s` in gallery) for moving subjects/action.

---

## Installation / Instalación

### Option A: Standalone APK (Recommended — Plug & Play)
1. Download **`RMX2202_GCam_Port.apk`** from **[Releases](https://github.com/angelmsz/rmx2202-gcam/releases/latest)**.
   - *Note:* Uses package `com.ss.android.ugc.aweme` (required on non-root Realme UI for OPLUS camera HAL compatibility; cannot coexist with TikTok China).
2. Install the APK and grant Camera / Storage / Location permissions.
3. Open **RMX2202 GCam** — the calibrated configuration and both `.c` noise models auto-seed on first launch. Ready to shoot!

### Option B: Config + Noise Models Only (for existing AGC 9.2.14 V14.0 users)
If you already have stock `AGC9.2.14_V14.0` installed:
1. Copy `config_pack/rmx2202_imx682.c` and `config_pack/rmx2202_hi846.c` to `/sdcard/Download/AGC.9.2/noise/`.
2. Copy `config_pack/RMX2202_GCam.agc` to `/sdcard/Download/AGC.9.2/configs/`.
3. Open AGC → Top-right icon → **Load Configs** → select **`RMX2202_GCam.agc`** → **Load**.

---

## Honest Note on 0.6x UltraWide (No Root) / Nota sobre el 0,6x sin root

On stock non-root Realme UI (Android 14), Realme's `/odm/etc/camera/CameraHWConfiguration.config` restricts third-party apps on the `0.6x` auxiliary sensor (`ID 2`, SK Hynix `HI846`, 8 MP f/2.3) to a cropped sensor mode and single-frame JPEG fallback.
- **Best practice without root:** Use **RMX2202 GCam** for **1x (day, indoor, night) and Selfie**, and use the **stock Realme Camera** whenever you need a full-FOV `0.6x` ultrawide shot.

---

## SHA-256 Checksums

Verify downloads against [`SHA256SUMS.txt`](SHA256SUMS.txt):

```text
e1779dc7f200db056a84176b39a2673489e1efb9740724ac98fe721c959f5df3  RMX2202_GCam_Port.apk
8236fea50d1373ad2dd426f21840f423d8adec88fd9a428e110e5bcd67c5e18a  config_pack/RMX2202_GCam.agc
393f380f7dcb40b02e8da618f360e071410304fde6a45cae212d9a6716075a65  config_pack/rmx2202_imx682.c
9600c7779939499fe08838ce70a66ccc6fe1b23f4b24c57938869e3be0bd1e7e  config_pack/rmx2202_hi846.c
```

---

## Credits

- **Google Camera** & **BigKaka (AGC 9.2.14 V14.0)** for the base GCam mod.
- Built, empirically calibrated, and visually validated on real **Realme GT 5G (`RMX2202`)** hardware.
