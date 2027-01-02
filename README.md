# spi-sensor-verif

An SPI temperature-sensor controller in Verilog, verified with a cocotb (Python) testbench.

> **Status: work in progress.** The basic blocks and the SPI controller are done; the controller reads 16-bit values from a Python sensor model and raises an over-temperature alarm. Next: verification plan, scoreboard and constrained-random tests.

## Planned scope
- **Design:** start/done handshake, SPI clock generation, 16-bit receive, over-temperature alarm
- **Verification:** sensor model, scoreboard, constrained-random tests, functional coverage, seeded-bug scoring, CI

## Progress
| Block | RTL | Tests |
|---|---|---|
| 8-bit counter | done | 5 tests passing (reset, count, hold, wrap, synchronous reset) |
| 8-bit shift register | done | 5 tests passing (shift-in, hold, 100 random bits vs. a Python model, reset priority, synchronous reset) |
| Clock divider (HALF=4) | done | 2 tests passing (pattern vs. a Python model, reset) |
| Edge detector | done | 3 tests passing (reset, single pulse, reset during a rising edge) |
| Traffic-light FSM | done | 4 tests passing (reset, full cycle, hold, recovery from the unused state) |
| SPI controller | done | 5 tests passing (one read; five back-to-back reads incl. 0x0000, 0xFFFF, 0xAAAA, 0x8001; end of read; start ignored while busy; over-temperature alarm with boundary values) |

## Quick start
Requires Icarus Verilog, Python 3, and cocotb.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install cocotb pytest
make -C tests                 # counter (default)
make -C tests DUT=shift_reg   # shift register
```

Run every block:

```bash
for d in counter shift_reg clk_div edge_det traffic_fsm spi_ctrl; do make -C tests DUT=$d; done
```

Waveforms: add `WAVES=1`; the file is written to `tests/sim_build/<block>/`.

## Layout
```
rtl/     Verilog design
tests/   cocotb testbenches and Makefile
```