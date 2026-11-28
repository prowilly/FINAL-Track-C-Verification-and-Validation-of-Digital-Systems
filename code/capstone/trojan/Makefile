# cocotb flow for secure_gate (Track C).
# Override DUT and SIM_BUILD to run the unchanged suite on the Trojan variant.
TOPLEVEL_LANG ?= verilog
SIM           ?= icarus

DUT ?= $(CURDIR)/secure_gate_clean.sv
VERILOG_SOURCES = $(DUT)
TOPLEVEL = secure_gate
MODULE   = test_smoke,test_final

export PYTHONPATH := $(CURDIR)/../../lib:$(PYTHONPATH)

include $(shell cocotb-config --makefiles)/Makefile.sim
