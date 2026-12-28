DUT ?= counter

SIM ?= icarus
TOPLEVEL_LANG ?= verilog
SIM_BUILD = sim_build/$(DUT)

VERILOG_SOURCES += $(CURDIR)/../rtl/$(DUT).v
COCOTB_TOPLEVEL = $(DUT)
COCOTB_TEST_MODULES = test_$(DUT)

include $(shell cocotb-config --makefiles)/Makefile.sim