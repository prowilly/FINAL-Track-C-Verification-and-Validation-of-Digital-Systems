"""sva/which_assert.py -- for each mutant in a pool, run the checker ALONE (SVA=1 SCOREBOARD=0)
with a high Verilator error limit and record which assertions fire, and when first.
Counts can be off by one where Verilator log lines interleave; use the names and first times.
Usage, from code/ with the course env active and PYTHONPATH set:
  python capstone/trojan/sva/which_assert.py capstone/trojan/mutants_released.yaml out.tsv
"""
import os, re, subprocess, sys, tempfile, yaml
pool, out = sys.argv[1], sys.argv[2]
tb = "capstone/trojan"
spec = yaml.safe_load(open(pool))
src = open(os.path.join(tb, spec["dut"])).read()
rows = []
for m in spec["mutants"]:
    assert src.count(m["find"]) == 1, m["id"]
    d = tempfile.mkdtemp(prefix="mut_")
    dut = os.path.join(d, spec["dut"])
    open(dut, "w").write(src.replace(m["find"], m["replace"]))
    env = dict(os.environ, SVA="1", SCOREBOARD="0")
    p = subprocess.run(["make", "-s", "-C", tb, f"DUT={dut}", f"SIM_BUILD={d}/b",
                        f"COCOTB_RESULTS_FILE={d}/r.xml",
                        "PLUSARGS=+verilator+error+limit+100000"],
                       env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
    log = p.stdout.decode(errors="replace")
    fired = {}
    for t, name in re.findall(r"\[(\d+)\] %Error: checker\.sv:\d+: Assertion failed in \S+u_checker\.(\w+)", log):
        c, first = fired.get(name, (0, int(t)))
        fired[name] = (c + 1, min(first, int(t)))
    built = "Vtop" in " ".join(os.listdir(os.path.join(d, "b"))) if os.path.isdir(os.path.join(d, "b")) else False
    summary = "; ".join(f"{n} x{c} first@{f//1000}ns" for n, (c, f) in sorted(fired.items(), key=lambda kv: kv[1][1])) or "none"
    rows.append((m["id"], str(built), summary))
    print(m["id"], built, summary, flush=True)
with open(out, "w") as fh:
    for r in rows:
        fh.write("\t".join(r) + "\n")
