# module spi_ctrl #(parameter HALF = 2) (
#     input clk, input rst,
#     input start,             // 1-cycle pulse: begin one read
#     input [15:0] limit,      // alarm threshold, same units as data
#     output reg busy,         // 1 while a read is in progress
#     output reg done,         // 1-cycle pulse when data is valid
#     output reg [15:0] data,  // last complete reading
#     output reg cs_n,         // chip select, active low
#     output reg sclk,         // SPI clock, idle low (mode 0)
#     output reg alarm,        // 1 while the last reading is above limit
#     input miso);
#
# - rst=1: cs_n=1, sclk=0, busy=0, done=0, data=0 (synchronous)
# - idle + start=1: cs_n goes low, busy goes high
# - while busy: sclk toggles every HALF clk cycles, starting low
#   (so cs_n is low for HALF cycles before the first sclk rise)
# - on each sclk rising edge: shift miso into an internal register, MSB first
# - after 16 rising edges: cs_n goes high, data <= the 16 bits,
#   done=1 for one clk cycle, busy goes low, back to idle
# - start is ignored while busy
# - rst=1: alarm=0
# - when a read finishes (same edge as done): alarm <= (reading > limit)
# - alarm holds its value until the next read finishes

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge, RisingEdge, Timer


async def start_and_reset(dut):
    """Start the clock, hold reset for 2 cycles, then release it."""
    Clock(dut.clk, 10, unit="ns").start()   
    dut.rst.value = 1
    dut.start.value = 0   
    dut.miso.value = 0
    dut.limit.value = 0xFFFF                                        
    await ClockCycles(dut.clk, 2)
    dut.rst.value = 0

async def sensor_model(dut, value):
    """Act as the sensor for one read: drive value on miso, MSB first."""
    await FallingEdge(dut.cs_n)        # wait until the controller selects us
    for i in range(15,-1,-1):               # bit 15 down to bit 0
        dut.miso.value = (value >> i) & 1         # bit i of value
        await FallingEdge(dut.sclk)    # controller read it on the rise; next bit on the fall

async def read_once(dut, value):
    """Run one read with the sensor model driving value; return data as int."""
    cocotb.start_soon(sensor_model(dut, value))
    await pulse_start(dut)
    for _ in range(200):
        await FallingEdge(dut.clk)
        if dut.done.value == 1:
            break
    assert dut.done.value == 1, "done never came within 200 cycles"
    return int(dut.data.value)

async def pulse_start(dut):
    """Drive a 1-cycle start pulse."""
    await FallingEdge(dut.clk) 
    dut.start.value = 1
    await ClockCycles(dut.clk, 1)
    await FallingEdge(dut.clk) 
    dut.start.value = 0

@cocotb.test()
async def test_read_one(dut):
    await start_and_reset(dut)
    got = await read_once(dut, 400)
    assert got == 400, f"expected 0x0190, got {got:#06x}"


values = [400, 0x0000, 0xFFFF, 0xAAAA, 0x8001]

@cocotb.test()
async def test_read_five(dut):
    await start_and_reset(dut)
    for v in values:
        got = await read_once(dut, v)
        assert got == v, f"expected {v:#06x}, got {got:#06x}"


@cocotb.test()
async def test_end_of_read(dut):
    await start_and_reset(dut)
    await read_once(dut, 0xAAAA)
    assert dut.sclk.value == 0, "sclk should be idle low when done"
    assert dut.cs_n.value == 1,  "cs_n should be high when done"
    assert dut.busy.value == 0, "busy should be low when done"
    await ClockCycles(dut.clk, 1)
    await FallingEdge(dut.clk) 
    assert int(dut.done.value) == 0, "done should last exactly one cycle"


@cocotb.test()
async def test_start_ignored_while_busy(dut):
    await start_and_reset(dut)
    cocotb.start_soon(sensor_model(dut, 0x8001))
    await pulse_start(dut)
    await ClockCycles(dut.clk, 20)
    await FallingEdge(dut.clk) 
    assert dut.busy.value == 1, "precondition: the read should still be in progress after 20 cycles"
    await pulse_start(dut)
    for _ in range(200):
        await FallingEdge(dut.clk)
        if dut.done.value == 1:
            break
    assert dut.done.value == 1, "done never came within 200 cycles"
    assert int(dut.data.value) == 0x8001, f"expected 0x8001, got {int(dut.data.value):#06x}"
    for _ in range(20):
        await ClockCycles(dut.clk, 1)
        await FallingEdge(dut.clk)
        assert dut.cs_n.value == 1, "Second read should not be started"

cases = [(400, 0), (1200, 0), (1201, 1), (400, 0), (0xFFFF, 1)]

@cocotb.test()
async def test_alarm(dut):
    await start_and_reset(dut)
    dut.limit.value = 1200
    for v, expect in cases:
        await read_once(dut, v)
        assert int(dut.alarm.value) == expect, f"value {v:#06x}: expected alarm {expect}, got {int(dut.alarm.value)}"