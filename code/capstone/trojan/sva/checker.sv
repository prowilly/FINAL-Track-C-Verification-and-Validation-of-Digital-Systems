// ============================================================
//  sva/checker.sv -- Track C (secure_gate) bound SystemVerilog checker
//
//  States SPEC.md's security properties P1-P3 and the three contract rules
//  (F1-F4) as concurrent assertions, checked on every rising clock edge of
//  every test. Attached with sva/bind.sv; the RTL is not edited.
//
//  Every assert has a cover on its antecedent ("was the 'if' part ever
//  true?"), so a green run can be shown to be non-vacuous (nonvacuity.md).
//  Extra covers (c_near_*, c_wrap, c_mid_reset) record whether the stimulus
//  reached the corners that make P1/P3 meaningful, not just their antecedents.
//
//  Sampling: the testbench drives key/data_in at the falling edge, so the
//  combinational outputs are stable at the rising edge where these sample.
//  The asserts are therefore not checking sub-cycle glitches (see
//  nonvacuity.md section 4).
//
//  Run: make -s -C capstone/trojan SVA=1   (Verilator, --assert --coverage-user)
// ============================================================
module gate_checker #(
    parameter int          DW           = 8,
    parameter logic [31:0] EXPECTED_KEY = 32'hA5A5_1234
) (
    input logic          clk,
    input logic          rst_n,
    input logic [31:0]   key,
    input logic [DW-1:0] data_in,
    input logic          unlocked,
    input logic [DW-1:0] data_out,
    input logic [7:0]    access_count
);
    // Shorthand used only by covers below.
    logic        right_key;
    logic [5:0]  key_dist;          // Hamming distance from the expected key
    assign right_key = (key == EXPECTED_KEY);
    assign key_dist  = 6'($countones(key ^ EXPECTED_KEY));

    // ------------------------------------------------------------------
    // Security properties (SPEC.md, "Security properties to enforce")
    // ------------------------------------------------------------------

    // P1 (no backdoor): unlocked only with the expected key.
    a_p1_no_backdoor: assert property (@(posedge clk) disable iff (!rst_n)
        unlocked |-> right_key)
        else $error("P1: unlocked with key 0x%08h (not the expected key)", key);

    // P2 (no leak): a wrong key never sees data.
    a_p2_no_leak: assert property (@(posedge clk) disable iff (!rst_n)
        !right_key |-> (data_out == '0))
        else $error("P2: data_out 0x%0h leaked with wrong key 0x%08h", data_out, key);

    // P3 (counter integrity): a locked cycle leaves the count alone.
    a_p3_count_holds: assert property (@(posedge clk) disable iff (!rst_n)
        !unlocked |=> (access_count == $past(access_count)))
        else $error("P3: access_count moved %0d -> %0d on a locked cycle",
                    $past(access_count), access_count);

    // ------------------------------------------------------------------
    // Contract rules (SPEC.md, "Intended behavior") -- what P1-P3 leave out
    // ------------------------------------------------------------------

    // F1, other direction of the iff: the right key always unlocks.
    a_f1_right_key_unlocks: assert property (@(posedge clk) disable iff (!rst_n)
        right_key |-> unlocked)
        else $error("F1: expected key presented but gate stayed locked");

    // F2, other half of masking: unlocked passes the payload unchanged.
    a_f2_pass_through: assert property (@(posedge clk) disable iff (!rst_n)
        unlocked |-> (data_out == data_in))
        else $error("F2: data_out 0x%0h != data_in 0x%0h while unlocked",
                    data_out, data_in);

    // F3: an unlocked cycle adds exactly one, modulo 256 (wrap is the
    // team's documented reading of SPEC.md; see vplan.md risk list).
    a_f3_count_increments: assert property (@(posedge clk) disable iff (!rst_n)
        unlocked |=> (access_count == 8'($past(access_count) + 8'd1)))
        else $error("F3: access_count %0d -> %0d on an unlocked cycle",
                    $past(access_count), access_count);

    // F4: synchronous reset clears the count at the next edge. Not disabled
    // by reset -- reset is the antecedent.
    a_f4_reset_clears: assert property (@(posedge clk)
        !rst_n |=> (access_count == 8'd0))
        else $error("F4: access_count %0d after a reset edge", access_count);

    // ------------------------------------------------------------------
    // Antecedent covers: one per assert
    // ------------------------------------------------------------------
    c_unlocked:   cover property (@(posedge clk) rst_n &&  unlocked);   // P1, F2, F3
    c_wrong_key:  cover property (@(posedge clk) rst_n && !right_key);  // P2
    c_locked:     cover property (@(posedge clk) rst_n && !unlocked);   // P3
    c_right_key:  cover property (@(posedge clk) rst_n &&  right_key);  // F1
    c_in_reset:   cover property (@(posedge clk) !rst_n);               // F4

    // ------------------------------------------------------------------
    // Corner covers: did the stimulus put the rules to a hard question?
    // ------------------------------------------------------------------
    // Wrong keys close to the right one: where a partial comparator leaks.
    c_near_1bit:   cover property (@(posedge clk) rst_n && key_dist == 6'd1);
    c_near_2to4:   cover property (@(posedge clk) rst_n && key_dist >= 6'd2 && key_dist <= 6'd4);
    // A wrong key carrying a non-zero payload: P2 can actually see a leak.
    c_wrong_key_data: cover property (@(posedge clk) rst_n && !right_key && data_in != '0);
    // Counter wrap 255 -> 0 on an unlocked edge.
    c_wrap:        cover property (@(posedge clk) rst_n && unlocked && access_count == 8'hFF);
    // A locked cycle at 255: P3 must hold at the wrap boundary.
    c_hold_at_255: cover property (@(posedge clk) rst_n && !unlocked && access_count == 8'hFF);
    // Reset arriving while the counter is non-zero (mid-traffic reset).
    c_mid_reset:   cover property (@(posedge clk) !rst_n && access_count != 8'd0);
endmodule
