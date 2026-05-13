# Keil and CMSIS-DAP Checks

Use this before trusting waveform results:

1. Confirm Windows enumerates CMSIS-DAP, commonly `VID_C251&PID_F001`, often with a COM port.
2. Confirm Keil/MDK project target matches the board MCU.
3. Build with Keil command line or UI and require `0 Error(s)`.
4. Flash using CMSIS-DAP/SWD and require `Erase Done`, `Programming Done`, and `Verify OK`.
5. Run the board independently before attaching Saleae channels.

Example log evidence from the session:

```text
"STC_test\STC_test.axf" - 0 Error(s), 0 Warning(s).
Erase Done.Programming Done.Verify OK.Flash Load finished
```
