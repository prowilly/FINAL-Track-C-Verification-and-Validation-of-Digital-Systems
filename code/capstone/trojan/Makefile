# cocotb flow for secure_gate (Track C).
# Override DUT and SIM_BUILD to run the unchanged suite on the Trojan variant.
TOPLEVEL_LANG ?= verilog
SIM           ?= icarus

DUT ?= $(CURDIR)/secure_gate_clean.sv
VERILOG_SOURCES = $(DUT)
TOPLEVEL = secure_gate
MODULE   = test_smoke,test_final

export PYTHONPATH := $(CURDIR)/../../lib:$(PYTHONPATH)

# SVA=1: bind sva/checker.sv (P1-P3, F1-F4, covers) into secure_gate and run on
# Verilator with its assertion engine and cover counting. Default runs (and the
# mutation harness without SVA=1) stay on Icarus and are unchanged.
#   make -s SVA=1                                            clean gate
#   make -s SVA=1 DUT=$PWD/secure_gate_trojan.sv             trojan gate
# Each DUT gets its own build dir, so the clean and trojan models never mix.
# The harness passes SIM_BUILD on the command line, which overrides this one.
ifeq ($(SVA),1)
override SIM := verilator
VERILOG_SOURCES += $(CURDIR)/sva/checker.sv \
                   $(CURDIR)/sva/bind.sv
EXTRA_ARGS += --assert --coverage-user
SIM_BUILD ?= $(CURDIR)/sim_build_sva_$(notdir $(basename $(DUT)))
endif

include $(shell cocotb-config --makefiles)/Makefile.sim
