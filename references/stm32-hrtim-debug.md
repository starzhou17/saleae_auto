# STM32 HRTIM Debug Reference

Known-good mapping from the captured STC_test session:

| Saleae | STM32F334 pin | HRTIM signal |
|---|---|---|
| CH0 | PA8 | HRTIM1_CHA1 |
| CH1 | PA9 | HRTIM1_CHA2 |
| CH2 | PA10 | HRTIM1_CHB1 |
| CH3 | PA11 | HRTIM1_CHB2 |

Expected measurement for Period 2048, Compare 1024, HRTIM clock 128 MHz and prescaler MUL32:

- Frequency: about 2 MHz.
- Duty: about 50%, usually reported around 48-50% at 24 MS/s due quantization and dead time.
- CH0 and CH1: complementary.
- CH2 and CH3: complementary.
- Dead time: too small for a 24 MHz logic analyzer to measure precisely.

Diagnosis:

- Four stable channels: timer output and wiring are broadly healthy.
- A1/B1 present but A2/B2 missing: check complementary output config and physical pins.
- All channels missing: check board power, red status LED, HRTIM startup calls, GND, sample rate, and pin mapping.
- Wrong frequency: check flashed firmware, clock tree, HRTIM period, prescaler, and compare config.
