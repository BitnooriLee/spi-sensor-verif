# Spec for the design under test (to be written in rtl/counter.v):
#   module counter(input clk, input rst, input en, output reg [7:0] q);
#   - rst=1: q becomes 0 on the next rising clock edge (synchronous, active-high)
#   - en=1: q increments by 1 every clock; en=0: q holds its value
#   - after 255, q wraps to 0

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge


@cocotb.test()
async def test_reset_clears(dut):
    Clock(dut.clk, 10, unit="ns").start()   

    dut.rst.value = 1                        
    dut.en.value = 1                         
    await ClockCycles(dut.clk, 3)            

    await FallingEdge(dut.clk)               
    assert dut.q.value == 0, f"After reset, q is not 0: {dut.q.value}"