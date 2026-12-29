# module traffic_fsm(input clk, input rst, input tick, output reg [1:0] state);
# states: RED = 0, GREEN = 1, YELLOW = 2
# - rst=1: state = RED on the next rising edge (synchronous, priority over tick)
# - tick=1: move one step on the rising edge: RED -> GREEN -> YELLOW -> RED
# - tick=0: hold the current state
# - state 3 is unused; if it ever appears, go to RED on the next edge with tick=1

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge, Timer

RED, GREEN, YELLOW = 0, 1, 2

async def start_and_reset(dut):
    """Start the clock, hold reset for 2 cycles, then release it."""
    Clock(dut.clk, 10, unit="ns").start()   
    dut.rst.value = 1       
    dut.tick.value = 0                                        
    await ClockCycles(dut.clk, 2)
    dut.rst.value = 0



@cocotb.test()
async def test_reset(dut):
    await start_and_reset(dut) 
    await FallingEdge(dut.clk)     
    assert dut.state.value == RED, f"After reset, expected RED, but {dut.state.value}"



@cocotb.test()
async def test_cycle(dut):
    await start_and_reset(dut) 
    expect = [GREEN, YELLOW, RED, GREEN, YELLOW, RED]
    actual = []
    for i in range(6):
        dut.tick.value = 1
        await ClockCycles(dut.clk, 1) 
        await FallingEdge(dut.clk)    
        actual.append(int(dut.state.value))
    assert expect == actual, f" expected {expect}, got {actual}"

@cocotb.test()
async def test_hold(dut):
    await start_and_reset(dut) 
    dut.tick.value = 1
    await ClockCycles(dut.clk, 2) 
    await FallingEdge(dut.clk)
    assert dut.state.value == YELLOW, f" expected YELLOW, but {dut.state.value}"
    dut.tick.value = 0
    await ClockCycles(dut.clk, 2) 
    await FallingEdge(dut.clk)
    assert dut.state.value == YELLOW, f"tick=0 should hold YELLOW, but {dut.state.value}"


@cocotb.test()
async def test_illegal_state(dut):
    await start_and_reset(dut)
    await FallingEdge(dut.clk)
    dut.state.value = 3
    await Timer(1, unit="ns")  
    assert dut.state.value == 3, "precondition: state was not forced to 3"
    dut.tick.value = 1
    await ClockCycles(dut.clk, 1) 
    await FallingEdge(dut.clk)
    assert dut.state.value == RED, f"expected RED, but {dut.state.value}"

