# Spec for the design under test (to be written in rtl/shift_reg.v):
#   module shift_reg(input clk, input rst, input en, input din, output reg [7:0] q);
#   - rst=1: q becomes 0 on the next rising edge (synchronous, priority over en)
#   - en=1: on each rising edge, shift q left by one and put din into bit 0
#   - en=0: q holds

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge
import random
from cocotb.triggers import Timer 

async def start_and_reset(dut):
    """Start the clock, hold reset for 2 cycles, then release it."""
    Clock(dut.clk, 10, unit="ns").start()   
    dut.rst.value = 1                        
    dut.en.value = 0 
    dut.din.value = 0                        
    await ClockCycles(dut.clk, 2)
    dut.rst.value = 0


@cocotb.test()
async def test_add_bit(dut):
    await start_and_reset(dut)
    pattern = 0b10110001 
    dut.en.value = 1
    for i in range(7,-1,-1):
        dut.din.value = (pattern >> i) & 1
        await ClockCycles(dut.clk, 1)
    await FallingEdge(dut.clk)
    assert dut.q.value == pattern, f"expected {pattern:08b}, got {int(dut.q.value):08b}"



@cocotb.test()
async def test_hold(dut):
    await start_and_reset(dut) 
    dut.en.value = 1
    dut.din.value = 1
    await ClockCycles(dut.clk, 3)  
    await FallingEdge(dut.clk) 
    v = int(dut.q.value)
    dut.en.value = 0
    dut.din.value = 0
    await ClockCycles(dut.clk, 2) 
    await FallingEdge(dut.clk)  
    assert dut.q.value == v, f"expected {v:08b}, got {int(dut.q.value):08b}"



@cocotb.test()
async def test_random_bits(dut):
    """Shift in 100 random bits; q matches a Python model every cycle."""
    await start_and_reset(dut)
    dut.en.value = 1
    model = 0
    for n in range(100):
        bit = random.getrandbits(1)          # random 0 or 1
        dut.din.value = bit
        await ClockCycles(dut.clk, 1)        # the register takes the bit here
        model = ((model << 1) | bit) & 0xFF  # update the model the same way
        await FallingEdge(dut.clk)           # safe point to read
        assert dut.q.value == model, f"cycle {n}: expected {model:08b}, got {int(dut.q.value):08b}"



@cocotb.test()
async def test_register_reset(dut):
    await start_and_reset(dut)
    dut.en.value = 1
    dut.din.value = 1
    await ClockCycles(dut.clk, 1)
    dut.rst.value = 1 
    await ClockCycles(dut.clk, 1)
    await FallingEdge(dut.clk)

    assert dut.q.value == 0, f"register didn't reset"


@cocotb.test()
async def test_sync_reset(dut):
    """Reset must wait for the next rising edge (synchronous)."""
    await start_and_reset(dut)
    dut.en.value = 1
    dut.din.value = 1
    await ClockCycles(dut.clk, 3)        # q = 00000111
    await FallingEdge(dut.clk)           # middle of the cycle
    v = dut.q.value                              # value before reset (as int)
    dut.en.value = 0                     # stop shifting, so only reset can change q
    dut.rst.value = 1                    # assert reset mid-cycle
    await Timer(1, unit="ns")            # a little later, still before the next rising edge
    assert dut.q.value == v, f"q changed before the clock edge (async reset?): expected {v:08b}, got {int(dut.q.value):08b}"
    await ClockCycles(dut.clk, 1)        # now the rising edge
    await FallingEdge(dut.clk)
    assert dut.q.value == 0, f"q not cleared after the edge: got {int(dut.q.value):08b}"
