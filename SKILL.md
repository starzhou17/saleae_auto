---
name: saleae-auto
description: Use when debugging Saleae Logic or USB logic analyzers with STM32, HRTIM PWM outputs, CMSIS-DAP, Keil/MDK flashing, Saleae Socket API capture/export, or CH0-CH3 waveform frequency/duty/complement analysis.
---

# Saleae Auto

## Overview
Automate the repeatable parts of Saleae Logic 1.x and STM32 HRTIM bring-up: verify devices, keep power wiring safe, capture/export digital channels, and analyze PWM timing before changing firmware.

## Core Workflow
1. Confirm hardware safety first: developer board keeps its own VCC; Saleae connects USB to PC, GND to board GND, and channels only to logic-level GPIO.
2. Verify Windows sees the Saleae device and CMSIS-DAP before changing software settings.
3. If firmware was just built or flashed, verify the Keil build log and flash log before measuring waveforms.
4. Start Saleae Logic 1.x with `-socket` when automation is needed.
5. Capture at the highest available digital-only sample rate, export CH0-CH3 CSV, then analyze frequency, duty cycle, complement ratios, and phase delay.
6. Diagnose from evidence: stable expected PWM means hardware and timer output are likely healthy; missing channels imply wiring, GPIO mux, or timer output configuration issues.

## Quick Commands
Run these from PowerShell. Scripts accept `-Help` or `--help` where applicable.

```powershell
# Device and process check
.\scripts\check_devices.ps1

# Capture CH0-CH3 and export CSV through Saleae Socket API
python .\scripts\saleae_capture.py --channels 0 1 2 3 --seconds 0.005 --output C:\Users\zhouyun\Desktop\saleae_capture.csv

# Analyze a Saleae CSV export
python .\scripts\analyze_saleae_csv.py C:\Users\zhouyun\Desktop\saleae_capture.csv --channels 0 1 2 3
```

## HRTIM Baseline From This Session
For `STC_test` on STM32F334R8T6, the expected mapping was:

| Saleae | STM32 pin | Signal |
|---|---|---|
| CH0 | PA8 | HRTIM1_CHA1 |
| CH1 | PA9 | HRTIM1_CHA2 |
| CH2 | PA10 | HRTIM1_CHB1 |
| CH3 | PA11 | HRTIM1_CHB2 |

Expected result: about `2 MHz`, about `48-50%` duty, CH0/CH1 complementary, CH2/CH3 complementary. A 24 MHz analyzer cannot accurately measure tens-of-nanoseconds dead time; use it for coarse complement and frequency validation.

## References
- Safety and wiring: `references/wiring-safety.md`
- STM32 HRTIM checks: `references/stm32-hrtim-debug.md`
- Keil/CMSIS-DAP flashing: `references/keil-cmsis-dap.md`
- Saleae Legacy Socket API notes: `references/saleae-socket-api.md`

## Common Mistakes
- Do not power the board from Saleae channels.
- Do not connect Saleae channels to MOS switch nodes, inductors, high-side gates, or power rails.
- Do not trust a capture until sample rate is high enough for the target signal.
- Do not debug firmware before confirming the flashed binary, connected device, and exported waveform data.
