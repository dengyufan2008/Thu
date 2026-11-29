# Lab 2 Design Document

By Deng Yufan.

## 5.1 Methodology

### Prob 1

#### a. Earlier branch resolving logic

| Port / component | Function |
|:---:|:---:|
| `pc_ctrl_and` | ANDs `controlflow_or->out` with `hzunit->hazardFEEnable`, preventing the PC from being redirected with invalid operands while the pipeline is frozen |
| `mem_wr_src`| Offer MEM-stage write back value: load data/ALU result/PC+4. |

#### b. Forwarding unit

| Port | Function |
|:---:|:---:|
| `ex_reg_wr_idx` | Destination register index in EX, for EX→ID forwarding |
| `ex_reg_wr_en` | Whether the EX-stage instruction writes a register |
| `br_reg1_forwarding_ctrl` / `br_reg2_forwarding_ctrl` | Forwarding source for branch op1 in ID: ID/EX/MEM/WB |

#### c. Branch module

| Port| Function |
|:---:|:---:|
| `if_pc` | `pc_reg->out`, i.e. the "next PC" that the predictor selected for the instruction in ID |
| `id_pc4` | `ifid_reg->pc4_out`, PC+4 of the instruction in ID |
| `fe_enable` | `hzunit->hazardFEEnable`; when 0, correction is inhibited (operands invalid) |

---

### Prob 2

For `rv5s_eb` (with forwarding): only the load-use hazard needs to be detected.

For `rv5s_hz` (without forwarding): conflicts between EX/MEM/WB and rs1/rs2 of the instruction in ID must be detected and stalled until the writeback completes.

Correctness: the implementation works. For all 8 testcases, the final register file of both processors is identical to the reference model `rv5s` (both XLEN = 32 and 64), the retired-instruction counts match, and the console output matches the `EXPECTED OUTPUT` line at the top of each testcase.

---

### Prob 3

#### Branch History

Direction prediction policy: 2-bit saturating counters (local BHT).

Index: `PC[9:2]`, i.e. `(pc >> 2) & 0xFF`.

Counter encoding: `00` strongly not-taken, `01` weakly not-taken, `10` weakly taken, `11` strongly taken.

Initial value: all 0 (strongly not-taken), consistent with the IF-stage cold-start behaviour of "PC+4".

Data structure: `std::array<unsigned, 256> m_bht`, owned by `BranchPredictor`; `reset()` performs `fill(0)` (called by the GUI Reset button and by `reverse()`).

#### Branch Target history

Using a BTB, i.e. an associative table keyed by the branch instruction address.

Data structure: `std::map<VSRTL_VT_U, VSRTL_VT_U> m_btb` (branch full PC $\rarr$ target address). On a hit the target is output directly; on a miss it falls back to `branch_address + 4`. The capacity is unbounded, so there is no replacement.

---

### Prob 4

Steps: get the reference model running $\rarr$ replace stage by stage $\rarr$ debug and 对拍. Three interesting problems came up:

a. `computeTargetAddress()` performed an unsigned addition on 64-bit values, which dont equal the 32-bit PC when carrying. Functionality was still correct (the PC was always corrected), so all 8 testcases passed, but the prediction accuracy over the 100-iteration loop read 0%.

b. The assembler parses parentheses inside comments as operands, so a comment must not contain `(` or `)`.

## 5.2 Results

### Prob 1

| Testcase | rv5s cycles | rv5s_eb cycles | Change | Instructions | rv5s CPI | rv5s_eb CPI |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| test_hazard_0.S | 270 | 260 | −3.7% | 36 | 7.500 | 7.222 |
| test_hazard_1.S | 308 | 296 | −3.9% | 78 | 3.949 | 3.795 |
| test_hazard_2.S | 598 | 528 | −11.7% | 196 | 3.051 | 2.694 |
| test_hazard_3.S | 328 | 326 | −0.6% | 15 | 21.867 | 21.733 |
| test_branch_0.S | 299 | 290 | −3.0% | 57 | 5.246 | 5.088 |
| test_branch_1.S | 308 | 296 | −3.9% | 78 | 3.949 | 3.795 |
| test_branch_2.S | 1293 | 1096 | −15.2% | 531 | 2.435 | 2.064 |
| test_branch_3.S | 1214 | 1189 | −2.1% | 125 | 9.712 | 9.512 |
| branch test set, total | 3114 | 2871 | −7.8% | 791 | 3.937 | 3.630 |
| performance_1_matrix.c | 478127 | 475362 | −0.58% | 117015 | 4.086 | 4.062 |
| performance_2_ranpi.c | 271772 | 260106 | −4.29% | 121285 | 2.241 | 2.145 |
| performance, total | 749899 | 735468 | −1.9% | 238300 | 3.147 | 3.086 |

The gain comes from the difference in flush cost. The reference `rv5s` only knows the direction in EX, by which time both instructions in IF and ID have been fetched wrongly, so IF/ID and ID/EX must both be cleared, every taken branch costs 2 cycles. `rv5s_eb` resolves in ID and only clears IF/ID, only 1 cycle. The gain is therefore proportional to the taken-branch density.

---

### Prob 2

| Testcase | rv5s cycles | rv5s_eb cycles | rv5s_hz cycles | rv5s_hz CPI | Predictions | Wrong | Accuracy |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| test_hazard_0.S | 270 | 260 | 269 | 7.472 | 10 | 10 | 0.00% |
| test_hazard_1.S | 308 | 296 | 339 | 4.346 | 21 | 5 | 76.19% |
| test_hazard_2.S | 598 | 528 | 545 | 2.781 | 75 | 27 | 64.00% |
| test_hazard_3.S | 328 | 326 | 338 | 22.533 | 2 | 2 | 0.00% |
| test_branch_0.S | 299 | 290 | 319 | 5.596 | 10 | 3 | 70.00% |
| test_branch_1.S | 308 | 296 | 339 | 4.346 | 21 | 5 | 76.19% |
| test_branch_2.S | 1293 | 1096 | 1084 | 2.041 | 209 | 57 | 72.73% |
| test_branch_3.S | 1214 | 1189 | 1255 | 10.040 | 26 | 12 | 53.85% |
| branch test set, total | 3114 | 2871 | 2997 | 3.789 | 374 | 121 | 67.6% |
| performance_1_matrix.c | 478127 | 475362 | 696664 | 5.953 | 3887 | 821 | 78.88% |
| performance_2_ranpi.c | 271772 | 260106 | 355039 | 2.928 | 20137 | 6014 | 70.13% |
| performance, total | 749899 | 735468 | 1051703 | 4.413 | 24024 | 6835 | 71.55% |

**Explanation of the results:**

1. Prediction does reduce the branch cost. When the prediction is correct the branch costs no bubble, which is cheaper than the 2-cycle flush of `rv5s`
2. `rv5s_hz` has no forwarding, so any RAW hazard stalls until the writeback completes, this is the main reason it is slower on straight-line code (`hazard_3`, `branch_0/3`) and on the C benchmarks.

---

### Prob 3

#### a. Code Organisation

A loop in `main` calls four code regions in a time-sliced manner, emulating an "attacker process" and a "victim process" running time-multiplexed on one physical core:

```
main:  for round = 1..100:
           A_prime   (Attacker：3 taken, strongly taken)
           A_down    (Attacker: 1 not-taken, weakly taken)
           V_block   (Victim: secret branch, taken once)
           A_probe   (Attacker: detect)
       then exit
```

Each of the four regions is placed in its own `.align 1024` block, so the branch instruction share same BHT; the BTB is indexed by the full PC, so the four branches have independent target entries, meaning the only possible leakage path is the direction predictor.

#### b. Attacker and Victim Code

The secret bit is read from `s0` (x8) and injected from the command line: `--reginit 8=0` / `--reginit 8=1`.

Attacker (prime): branch A is always taken; it runs 3 times to drive its own BHT entry to `11` (strongly taken).

```asm
round:
    li   t3, 3
    j    A_prime
.align 1024
A_prime:
    beq  zero, zero, A_ptaken
    addi t0, t0, 1
A_ptaken:
    addi t3, t3, -1
    blt  zero, t3, A_ploop
    j    after_prime
```

Attacker (down):

```asm
.align 1024
A_down:
    bne  zero, zero, A_down_unused
A_down_unused:
    j    after_down
```

Victim: the direction of branch V is determined by the secret bit. Both paths are padded to 3 instructions so that the "path length" cannot become a leakage channel.

```asm
.align 1024
V_block:
    bne  s0, zero, V_taken      # secret = 1 then taken
    addi t5, t5, 1
    j    V_end
V_taken:
    addi t5, t5, 2
    j    V_end
V_end:
    j    after_victim
```

Attacker (probe): branch (a different address, also 1024-byte aligned) executes once more.

```asm
.align 1024
A_probe:
    beq  zero, zero, A_qtaken
    addi x0, x0, 0
A_qtaken:
    j    after_probe
```

#### c. Execution time observed by the attacker

The attacker cannot read the victim's data, but it can read the execution time of its own code. Ripes reports the cycle count directly, so running the same program with `secret = 0` and `secret = 1` is enough:

| Secret bit | Cycles | Instructions retired |
|:---:|:---:|:---:|
| `secret = 0` | 4125 | 2504 |
| `secret = 1` | 3928 | 2504 |
| Difference | 197 (5.0%) | 0 |

Control experiment (the only change: the victim block is aligned to 512 instead of 1024, so it lands in a different BHT entry):

| Secret bit | Cycles | Instructions |
|:---|:---:|:---:|
| `secret = 0` | 3931 | 2504 |
| `secret = 1` | 3931 | 2504 |
| Difference | 0 | 0 |

The leak disappears, proving that the difference really comes from the hardware state sharing one BHT counter.

Since #misprediction = 3 if ``secret = 0``, = 1 if ``secret = 1``, so difference = 2. Every miss cause 1 stall, so expect 200 cycles diffrence. The 3 cycle biased is because the initial empty value of BTB.

---

## 5.3 Question Answering

### Prob 1

A stall is the hazard unit producing enable/clear signals that are connected to the `enable` / `clear` ports of the pipeline registers, working together with the clock edge:

| Signal | Connected | Effect |
|:---:|:---:|:---:|
| `hazardFEEnable` | `pc_reg->enable`, `ifid_reg->enable` | When 0, PC and IF/ID keep their values $\rarr$ fetch and decode are frozen |
| `hazardIDEXEnable` | `idex_reg->enable` | When 0, ID/EX holds (e.g. during the ecall drain) |
| `hazardIDEXClear` | `idex_reg->clear` | Inserts a bubble: clears the instruction that has just entered EX (used for load-use) |
| `hazardEXMEMClear` / `hazardMEMWBEnable` | `clear` of EX/MEM, `enable` of MEM/WB | Used for ecall flushing and memory waits |

### Prob 2

Selection rule: use the prediction by default; let the branch module recover the PC only when the prediction is known to be wrong.

| Condition | `pc_src->select` | Data source | Cost |
|:---:|:---:|:---:|:---:|
| Prediction correct | `PREDICT` | `pc_src_if->out`: predicted taken then BTB target; predicted not-taken then `pc_4->out` | 0 cycles |
| Prediction wrong | `ACTUAL` | `pc_src_id->out`: actually taken then branch target; actually not-taken then **`ifid_reg->pc4_out`** | 1 cycle (re-fetch after clearing IF/ID) |
| Pipeline frozen | held | `pc_reg->enable = 0`, the PC is not updated | not counted |

Compare the next PC to see whether the prediction is correct.

### Prob 3

Taking `rv5s_hz` as an example, the handling of one misprediction:

| Cycle | Event |
|:---:|:---:|
| 0 | Branch X is in IF; the predictor gives a direction and a target, `pc_src_if` selects the next PC, and that PC is loaded into `pc_reg` at the clock edge |
| 1 | X enters ID; `BranchID` computes `actual_next_pc` from the real operands and compares it with `predicted_next_pc` and gets not equal |
| 1 | `wrong_pc_hazard_or` $\rarr$ `ifid_reg->clear = 1`, turning the instruction fetched on the predicted path into a bubble; `branch_final_select = ACTUAL` $\rarr$ `pc_src` selects `pc_src_id->out` (the branch target or `ifid_reg->pc4_out`) |
| 2 | Re-fetch from the correct address |

### Prob 4

Pros:

1. The flush cost of taken branches drops from 2 cycles to 1.
2. A stable gain without predictor, at low hardware cost.
3. Compared with prediction the behaviour is more deterministic, performance is analysable and predictable, and does not swing wildly with program patterns.

Cons:

1. A longer critical path, within one cycle ID must complete register file read $\rarr$ 4-way forwarding select $\rarr$ compare $\rarr$ target address addition $\rarr$ PC selection.
2. A more complex forwarding network, four sources (ID/EX/MEM/WB).
3. Worse than prediction. With a correct prediction a branch costs nothing, whereas resolving in ID pays a fixed 1 cycle for every taken branch.

### Prob 5

Isolate predictor state, initialize the predictor again on context switches.
