// sva/bind.sv -- attach gate_checker inside every secure_gate instance.
// .* connects ports by name (clk, rst_n, key, data_in, unlocked, data_out,
// access_count); the parameters follow the gate's own, so a gate built with
// a different EXPECTED_KEY or DW is checked against its own values.
// Works on both secure_gate_clean.sv and secure_gate_trojan.sv unchanged.
bind secure_gate gate_checker #(.DW(DW), .EXPECTED_KEY(EXPECTED_KEY)) u_checker (.*);
