#module clk_div #(parameter HALF = 4) (input clk, input rst, output reg clk_out);
#- rst=1: clk_out = 0 and the internal count = 0 on the next rising edge (synchronous)
#- after reset, clk_out toggles every HALF rising edges of clk
#  (HALF cycles low, HALF cycles high, repeat; period = 2*HALF cycles, 50% duty)

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge
from cocotb.triggers import Timer 


async def start_and_reset(dut):
    """Start the clock, hold reset for 2 cycles, then release it."""
    Clock(dut.clk, 10, unit="ns").start()   
    dut.rst.value = 1                                               
    await ClockCycles(dut.clk, 2)
    dut.rst.value = 0

HALF = 4 
@cocotb.test()
async def test_pattern(dut):
    await start_and_reset(dut)
    actual = []
    for i in range(16):
        await ClockCycles(dut.clk, 1) 
        await FallingEdge(dut.clk)    
        actual.append(int(dut.clk_out.value))
    expect = [((n+1)//HALF) % 2 for n in range(16)]
    assert expect == actual, f" expected {expect}, got {actual}"



@cocotb.test()
async def test_reset_low(dut):
    await start_and_reset(dut)                        
    await ClockCycles(dut.clk, HALF)  
    await FallingEdge(dut.clk)      
    assert dut.clk_out.value == 1, f"clk_out is not 1!"     
    dut.rst.value = 1   
    await ClockCycles(dut.clk, 1) 
    await FallingEdge(dut.clk)     
    assert dut.clk_out.value == 0, f"After reset, clk_out is not 0: {dut.clk_out.value}"

