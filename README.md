# spi-sensor-verif

An SPI temperature-sensor controller in Verilog, verified with a cocotb (Python) testbench.

> **Status: work in progress.** Currently building the basic blocks (counter, shift register, clock divider, FSM, edge detector) before the SPI controller.

## Planned scope
- **Design:** start/done handshake, SPI clock generation, 16-bit receive, over-temperature alarm
- **Verification:** sensor model, scoreboard, constrained-random tests, functional coverage, seeded-bug scoring, CI

## Progress
| Block | RTL | Tests |
|---|---|---|
| 8-bit counter | done | 4 tests passing (reset, count, hold, wrap) |
| 8-bit shift register | done | 2 tests passing (shift-in, hold) |
## Quick start
Requires Icarus Verilog, Python 3, and cocotb.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install cocotb pytest
make -C tests
```

## Layout
```
rtl/     Verilog design
tests/   cocotb testbenches and Makefile
```