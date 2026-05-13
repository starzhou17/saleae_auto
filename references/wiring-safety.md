# Wiring Safety

- Keep the STM32 board powered from its normal VCC source. Saleae measures logic levels; it does not power the board.
- Connect Saleae GND to board GND before connecting signal channels.
- Connect channels only to MCU GPIO or driver input logic nodes within the analyzer input range.
- Never connect analyzer channels to VCC, MOS switch nodes, inductors, high-side gates, half-bridge midpoints, 12 V, 20 V, or other power nodes.
- If the board behaves differently after connecting probes, disconnect CH0-CH3 immediately and re-check pin mapping.
