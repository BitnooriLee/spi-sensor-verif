# module edge_det(input clk, input rst, input sig, output reg rise);
# - rst=1: rise = 0 and prev = 0 on the next rising edge (synchronous)
# - every rising edge: rise <= sig & ~prev; prev <= sig
# - so rise is 1 for exactly one cycle after sig goes 0 -> 1


import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge


async def start_and_reset(dut):
    """Start the clock, hold reset for 2 cycles, then release it."""
    Clock(dut.clk, 10, unit="ns").start()   
    dut.rst.value = 1       
    dut.sig.value = 0                                        
    await ClockCycles(dut.clk, 2)
    dut.rst.value = 0

@cocotb.test()
async def test_reset(dut):
    await start_and_reset(dut) 
    await FallingEdge(dut.clk)     
    assert dut.rise.value == 0, f"After reset, rise is not 0: {dut.rise.value}"
    
    

@cocotb.test()
async def test_single_pulse(dut):
    await start_and_reset(dut)
    list_sig = [1, 1, 1, 0, 0]
    actual = []
    for i in range(5):
        dut.sig.value = list_sig[i]
        await ClockCycles(dut.clk, 1) 
        await FallingEdge(dut.clk)    
        actual.append(int(dut.rise.value))
    expect = [1, 0, 0, 0, 0]
    assert expect == actual, f" expected {expect}, got {actual}"



@cocotb.test()
async def test_reset_blocks_pulse(dut):
    await start_and_reset(dut)
    dut.sig.value = 0
    await ClockCycles(dut.clk, 1) 
    dut.sig.value = 1
    dut.rst.value = 1
    await ClockCycles(dut.clk, 1) 
    await FallingEdge(dut.clk) 
    assert dut.rise.value == 0, f" expected 0, got {dut.rise.value}"

