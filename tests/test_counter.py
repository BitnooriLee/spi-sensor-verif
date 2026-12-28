# Spec for the design under test (to be written in rtl/counter.v):
#   module counter(input clk, input rst, input en, output reg [7:0] q);
#   - rst=1: q becomes 0 on the next rising clock edge (synchronous, active-high)
#   - en=1: q increments by 1 every clock; en=0: q holds its value
#   - after 255, q wraps to 0


import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge
from cocotb.triggers import Timer 

async def start_and_reset(dut):
    """Start the clock, hold reset for 2 cycles, then release it."""
    Clock(dut.clk, 10, unit="ns").start()   
    dut.rst.value = 1                        
    dut.en.value = 0                         
    await ClockCycles(dut.clk, 2)
    dut.rst.value = 0

@cocotb.test()
async def test_reset_clears(dut):
    await start_and_reset(dut)                        
    dut.en.value = 1                         
    await ClockCycles(dut.clk, 3)            
    dut.rst.value = 1   
    await ClockCycles(dut.clk, 1) 
    await FallingEdge(dut.clk)               
    assert dut.q.value == 0, f"After reset, q is not 0: {dut.q.value}"


#test_counts_up	리셋 후 en=1, N클럭 뒤 q == N인지
@cocotb.test()
async def test_counts_up(dut):
    await start_and_reset(dut) 
    dut.en.value = 1
    await ClockCycles(dut.clk, 5)            
    await FallingEdge(dut.clk)               
    assert dut.q.value == 5, f"After reset and 5 clk, q is {dut.q.value}"


#몇 번 센 뒤 en=0, 몇 클럭 지나도 값이 그대로인지
@cocotb.test()
async def test_holds_when_disabled(dut):
    await start_and_reset(dut) 
    dut.en.value = 1
    await ClockCycles(dut.clk, 3)  
    await FallingEdge(dut.clk) 
    v = int(dut.q.value)
    dut.en.value = 0
    await ClockCycles(dut.clk, 5)            
    await FallingEdge(dut.clk)   
    assert dut.q.value == v, f"expected {v}, got {int(dut.q.value)}"


#255 다음이 0인지
@cocotb.test()
async def test_wraps_at_255(dut):
    await start_and_reset(dut) 
    dut.en.value = 1
    await ClockCycles(dut.clk, 255)   
    await FallingEdge(dut.clk)                 
    assert dut.q.value == 255, f"expected 255, got {int(dut.q.value)}"
    await ClockCycles(dut.clk, 1)
    await FallingEdge(dut.clk)   
    assert dut.q.value == 0, f"expected 0, got {int(dut.q.value)}"


@cocotb.test()
async def test_sync_reset(dut):
    """Reset must wait for the next rising edge (synchronous)."""
    await start_and_reset(dut)
    dut.en.value = 1
    await ClockCycles(dut.clk, 3)        # q = 0000011
    await FallingEdge(dut.clk)           # middle of the cycle
    v = int(dut.q.value)                              # value before reset (as int)
    dut.en.value = 0                     # stop counting, so only reset can change q
    dut.rst.value = 1                    # assert reset mid-cycle
    await Timer(1, unit="ns")            # a little later, still before the next rising edge
    assert dut.q.value == v, f"q changed before the clock edge (async reset?): expected {v:08b}, got {int(dut.q.value):08b}"
    await ClockCycles(dut.clk, 1)        # now the rising edge
    await FallingEdge(dut.clk)
    assert dut.q.value == 0, f"q not cleared after the edge: got {int(dut.q.value):08b}"