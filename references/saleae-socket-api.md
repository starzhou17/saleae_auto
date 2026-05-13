# Saleae Legacy Socket API Notes

Logic 1.x automation requires the legacy socket server, usually TCP port 10429.

- Start Logic with `Logic.exe -disablepopups -socket`.
- Check the port with `netstat -ano | Select-String 10429`.
- Useful commands: `GET_CONNECTED_DEVICES`, `GET_ALL_SAMPLE_RATES`, `SET_SAMPLE_RATE`, `SET_CAPTURE_SECONDS`, `CAPTURE`, `IS_PROCESSING_COMPLETE`, `EXPORT_DATA`.
- For Logic 1.2.x, legacy `EXPORT_DATA` proved more reliable than `EXPORT_DATA2` for CH0-CH3 CSV export.
- Export command shape used successfully:

```text
EXPORT_DATA, C:/path/out.csv, digital_channels, 0, 1, 2, 3, all_time, csv, headers, comma, time_stamp, separate, row_per_change, dec
```

If export creates only a header, check that the channel selection syntax matches the Logic version and that data exists in the active capture.
