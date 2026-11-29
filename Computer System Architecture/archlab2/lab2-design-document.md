# Lab 2 设计文档

> 结构严格对应 handout 第 5 部分（Write-up）。每题先以引用块给出原文问题，随后作答。
> 实现位置：`src/processors/RISC-V/rv5s_eb/`（4.1）、`src/processors/RISC-V/rv5s_hz/`（4.2 / 4.3）、`testcases/attack/spectre_demo.S`（4.3 演示代码）。

---

## 5.1 Methodology

### Q1. List the ports you added to implement the earlier branch resolving logic, the hazard unit, the forwarding unit, the branch module, the branch predictor, and the branch target buffer. Explain the functionality of each port.

> List the ports you added to implement the earlier branch resolving logic, the hazard unit, the forwarding unit, the branch module, the branch predictor, and the branch target buffer. Explain the functionality of each port.

**(a) 提前分支解析逻辑（`rv5s_eb.h`）**

这一层**没有新增端口声明**，只是实例化了两个新元件（端口由元件类型自动生成）：

| 新增元件 | 端口 | 功能 |
|---|---|---|
| `pc_ctrl_and`（`And<1,2>`） | `in[0]` ← `controlflow_or->out`；`in[1]` ← `hzunit->hazardFEEnable`；`out` → `pc_src->select`、`efsc_or->in[0]` | 用前段使能限定控制流：流水线冻结时操作数无效，禁止分支改写 PC；同时决定是否清除 IF/ID（1 拍惩罚） |
| `mem_wr_src`（`EnumMultiplexer<RegWrSrc, XLEN>`） | `MEMREAD` ← `data_mem->data_out`；`ALURES` ← `exmem_reg->alures_out`；`PC4` ← `exmem_reg->pc4_out`；`select` ← `exmem_reg->reg_wr_src_ctrl_out`；`out` → ID 级转发 mux 的 MEM 输入 | 提供 MEM 级**写回值**：load 数据 / ALU 结果 / PC+4。EX 级 `alu->res` 对 load 无效，`jal …` 的 link 值是 PC+4 而非 ALU 结果 |

**(b) 转发单元（`ForwardingEBUnit`）**

| 新增端口 | 方向 | 位宽 | 功能 |
|---|---|---|---|
| `ex_reg_wr_idx` | 输入 | 5 | EX 级目的寄存器索引，使 EX 级 ALU 结果可以直接旁路到 ID 级分支比较器（EX→ID 转发） |
| `ex_reg_wr_en` | 输入 | 1 | EX 级是否写寄存器；为 0 时不参与转发 |
| `br_reg1_forwarding_ctrl` | 输出 | 2（`ForwardingEBSrc`） | ID 级分支 op1 的转发来源：ID / EX / MEM / WB |
| `br_reg2_forwarding_ctrl` | 输出 | 2（`ForwardingEBSrc`） | ID 级分支 op2 的转发来源 |

同时新增枚举 `ForwardingEBSrc { IdStage, ExStage, MemStage, WbStage }`：比 EX 级使用的 `ForwardingSrc` 多一个 `ExStage`，用于把 EX 级 ALU 结果直通 ID。

**(c) 冒险检测单元（`HazardEBUnit`）**

**没有新增端口。** 提前解析后，唯一需要停顿的数据冒险仍是 load-use，骨架已有的 `id_reg1_idx` / `id_reg2_idx` / `ex_reg_wr_idx` / `ex_do_mem_read_en` 与输出 `hazardFEEnable` / `hazardIDEXClear` 已足够。唯一的变化是**把 `hazardFEEnable` 额外连到 `pc_ctrl_and->in[1]`**，作为「冻结时禁止纠正」的限定信号。

**(d) 分支模块（`BranchID`，`rv5s_hz`）**

| 新增端口 | 方向 | 位宽 | 功能 |
|---|---|---|---|
| `if_pc` | 输入 | XLEN | `pc_reg->out`：预测器在上一拍为 ID 级指令选出的「下一 PC」，用于与真实下一 PC 比较 |
| `id_pc4` | 输入 | XLEN | `ifid_reg->pc4_out`：ID 级指令的 PC+4（压缩指令为 PC+2），即「not-taken 时正确的下一 PC」 |
| `fe_enable` | 输入 | 1 | `hzunit->hazardFEEnable`；为 0 时禁止纠正（分支操作数尚未就绪） |

（`wrong_predict_pc`、`branch_final_select` 等输出端口在骨架中已声明，本实验只是实现其行为，未新增。）

**(e) 分支预测器（`BranchPredictor`）**

**没有新增端口。** 骨架已提供 `is_branch` / `branch_address` / `branch_address_update` / `branch_result_update` / `should_update` 以及 `taken` / `branch_predict`，足以完成预测与更新。新增的内容在组件内部——BHT 数据结构（见 Q3）。

**(f) 分支目标缓冲（`BranchTargetBuffer`）**

**没有新增端口。** 骨架的 `branch_address` / `branch_address_update` / `target_address_update` / `should_update` / `target_address` 已够用。新增的是内部的 BTB 表（见 Q3）。

**(g) 数据通路（`rv5s_hz.h`）**

**没有新增端口**，只有一处**连接改动**：`pc_src_id->get(PcSrcBranch::PC4)` 的来源由 `pc_4->out`（= `pc_reg + 4`）改为 `ifid_reg->pc4_out`（原因见 Q10）。

> **小结**：新增端口共 **7 个** —— 转发单元 4 个（`ex_reg_wr_idx`、`ex_reg_wr_en`、`br_reg1/2_forwarding_ctrl`）+ 分支模块 3 个（`if_pc`、`id_pc4`、`fe_enable`）；另新增 2 个元件实例（`pc_ctrl_and`、`mem_wr_src`）与新枚举 `ForwardingEBSrc`。其余端口均来自骨架，本实验只需重新连接或实现其行为。

---

### Q2. Describe the solution for detecting RAW hazards. Does your implementation work correctly? If not, do you have any reasons or observations?

> Describe the solution for detecting RAW hazards. Does your implementation work correctly? If not, do you have any reasons or observations?

**`rv5s_eb`（有转发）**：只需要检测 **load-use** 冒险。

- 判据：EX 级是 load（`idex_reg->mem_do_read_out = 1`）且目的寄存器 ≠ x0，且 `ex_reg_wr_idx` 等于 ID 级指令的 rs1 或 rs2。
- 处理：`hazardIDEXClear = 1` 清 ID/EX 插气泡，`hazardFEEnable = 0` 冻结 PC 与 IF/ID；下一拍 load 进入 MEM，其结果已可由 `mem_wr_src` 转发，分支在 ID 级重新求值。
- 其余 RAW 全部由 4 路转发（EX→ID、MEM→ID、WB→ID）消化，不停顿。

**`rv5s_hz`（无转发）**：必须检测 EX/MEM/WB 三级与 ID 级 rs1/rs2 的冲突并停顿，直到写回完成。判据里还要求 rs2 确实是寄存器操作数（`AluSrc2::REG2` 或 store 或分支），避免把立即数位当成寄存器号而误停。

**正确性结论：工作正常。** 8 个测试用例在两种处理器上最终寄存器堆都与参考模型 `rv5s` **逐寄存器完全一致**（RV32 与 RV64 两种 XLEN），指令退休数也一致；输出文本与用例头部 `EXPECTED OUTPUT` 完全吻合。

**观察（一个必须注意的细节）**：分支在 ID 级解析后，**流水线冻结时必须禁止纠正**。冻结期间寄存器堆读出的操作数仍是旧值，若此时仍按（错误的）比较结果改写 PC 并清除 IF/ID，会把正在 ID 级等待的分支指令本身清掉并跳到错误地址。因此 `pc_ctrl_and` 用 `hazardFEEnable` 限定控制流，`BranchID.wrongPredictPc()` 在 `fe_enable = 0` 时直接返回 0（Q9 中有更详细的讨论）。此外，`RegisterClEn` 的语义是「`enable = 0` 时即使 `clear = 1` 也不更新」，所以冻结时 IF/ID 与 PC 会一起保持，恢复后关系仍然正确。

---

### Q3. Describe the branch prediction policy you used. Describe the data structure you used to keep the branch history and branch target history.

> Describe the branch prediction policy you used. Describe the data structure you used to keep the branch history and branch target history.

**方向预测策略：2-bit 饱和计数器（bimodal / local BHT）。**

| 项 | 取值 |
|---|---|
| 表项数 | 256 |
| 索引 | `PC[9:2]`，即 `(pc >> 2) & 0xFF` |
| 计数器编码 | `00` 强不跳转、`01` 弱不跳转、`10` 弱跳转、`11` 强跳转 |
| 预测规则 | 计数 ≥ 2（即 `10` / `11`）时预测 taken，否则预测 not-taken |
| 更新规则 | taken → `min(c+1, 3)`；not-taken → `max(c-1, 0)` |
| 初值 | 全 0（强不跳转），与 IF 级「冷启动走 PC+4」一致 |

数据结构：`std::array<unsigned, 256> m_bht`，由 `BranchPredictor` 持有；`reset()` 时 `fill(0)`（GUI 的 Reset 按钮 / `reverse()` 会调用）。

索引只取低 10 位是**有意为之**：地址相差 1024 字节整数倍的两条分支会共享同一计数器条目。这正是任务 4.3 攻击所利用的硬件状态别名。

**目标预测：BTB，以分支指令地址为键的关联表。**

数据结构：`std::map<VSRTL_VT_U, VSRTL_VT_U> m_btb`（分支 PC → 目标地址）。命中时直接输出目标；未命中回退 `branch_address + 4`。容量不受限（本实验允许），因此不会发生替换。BTB 按**完整 PC** 索引，故本实验的泄漏只来自方向预测器（见 Q7 的对照实验）。

**更新时序**：分支在 ID 级被解析时写回 BHT / BTB；骨架提供的 `last_address_update` 寄存器与 `should_update` 一起保证「每条分支只更新一次」（流水线停顿时地址未变化，跳过更新）。

**关于 global-based prediction**：本实现是纯局部（per-PC）预测，没有使用全局历史，故 Q6 中没有全局预测的单独结果。

---

### Q4. How did you finish the lab? Show your debugging process if there is anything interesting.

> How did you finish the lab? Show your debugging process if there is anything interesting.

流程是「先跑通参考模型 → 再逐级替换 → 用差分测试定位」。差分测试指：同一份汇编同时在 `rv5s`（参考）与自己的处理器上跑，比较**最终寄存器堆**与**指令退休序列**，而不只比较控制台输出。调试中遇到三个有价值的问题：

**(1) 组合逻辑环：预测结果直接反馈回 ID 级。**
最初把 `branch_predictor->taken` / `branch_target_buffer->target_address` 直接接到 `BranchID` 用于校验预测，形成 `branch → BHT/BTB → branch` 的组合环。VSRTL 的传播栈按拓扑序建立，遇到环会**静默跳过**相关端口（`Component::propagateComponent` 要求所有输入已传播，否则直接 return）。现象极具迷惑性：程序 1 拍就「结束」，PC 读出未传播的哨兵值 `0xdeadbeef`，退出码仍为 0。定位方法是在 `finished()` 里打印每个 stage 的 `valid` / `pc`，发现只有 `pc_reg->out` 是 `0xdeadbeef`，再逐个 `isPropagated()` 检查 `pc_src` 的输入端口，确认 `pc_src_id` 从未被传播。
解决：不再回灌预测值，改为**比较下一条 PC**（`pc_reg->out` vs 分支模块算出的下一 PC），彻底断开环路。

**(2) 端口字典序陷阱：读到上一拍的输出端口。**
`wrongPredictPc()` 最初读取同组件的 `should_update` **输出端口**来判断「是否为控制流指令」。VSRTL 在同一周期内按端口名**字典序**传播组件的输出端口：`branch_final_select` 排在 `should_update` 之前，于是一次求值得到「不是控制流 → 不纠正」，另一次（`wrong_predict_pc` 输出）得到「是控制流且预测错误」，两个输出互相矛盾，表现为「预测正确却仍然纠正」。
定位：在两个 lambda 里同时打印入参，发现同周期内 `su`（`should_update`）一处为 0、一处为 1。
解决：把「是否为控制流」改成由 `instr` 直接计算的私有函数 `isControlFlow()`。

**(3) 32 位地址进位：每条分支都被判为预测错误。**
`computeTargetAddress()` 在 64 位变量里做无符号加法：`0xC + 0xFFFFFFFC = 0x100000008`，与 32 位 PC（`0x8`）永远不相等，于是**所有分支都被判为误预测**。功能仍然正确（总是纠正），所以 8 个用例全过，但性能完全废掉：100 次循环的预测准确率显示为 0%。
定位：打印 `if_pc` / `actual` 发现「两个值看起来相等却判定不等」——`%x` 只打印了低 32 位。
解决：`computeTargetAddress()` 的结果按 XLEN 掩码。修复后同一微基准准确率 0% → **97%**。

另外两处小坑：`jalr` 的汇编语法是 `jalr rd, rs1, imm`（`0(t6)` 形式不被 Ripes 汇编器接受）；汇编器会把注释里的括号当成操作数解析，因此注释里不能出现 `(` `)`。

---

## 5.2 Results

### Q5. Task 4.1 — 提前分支解析的周期数与平均 CPI

> Show the total cycle counts and the average CPI values when running the given testcases on your implementation with earlier branch resolving and on the basic processor model. Explain your results.

命令：`./build/Ripes --mode cli --proc <RV32_5S|RV32_5S_EB> --isaexts M -t <asm|c> --src <file> --cycles --iret`；C 程序使用 handout 指定的 `-O0` 编译参数与 `-nostdlib -lgcc` 链接参数。

| 测试用例 | rv5s 周期 | rv5s_eb 周期 | 变化 | 指令数 | rv5s CPI | rv5s_eb CPI |
|---|---:|---:|---:|---:|---:|---:|
| test_hazard_0.S | 270 | 260 | −3.7% | 36 | 7.500 | 7.222 |
| test_hazard_1.S | 308 | 296 | −3.9% | 78 | 3.949 | 3.795 |
| test_hazard_2.S | 598 | 528 | −11.7% | 196 | 3.051 | 2.694 |
| test_hazard_3.S | 328 | 326 | −0.6% | 15 | 21.867 | 21.733 |
| test_branch_0.S | 299 | 290 | −3.0% | 57 | 5.246 | 5.088 |
| test_branch_1.S | 308 | 296 | −3.9% | 78 | 3.949 | 3.795 |
| test_branch_2.S | 1293 | 1096 | −15.2% | 531 | 2.435 | 2.064 |
| test_branch_3.S | 1214 | 1189 | −2.1% | 125 | 9.712 | 9.512 |
| **branch 测试集平均** | **3114** | **2871** | **−7.8%** | **791** | **3.937** | **3.630** |
| performance_1_matrix.c | 478127 | 475362 | −0.58% | 117015 | 4.086 | 4.062 |
| performance_2_ranpi.c | 271772 | 260106 | −4.29% | 121285 | 2.241 | 2.145 |
| **performance 平均** | **749899** | **735468** | **−1.9%** | **238300** | **3.147** | **3.086** |

**结果解释：**

1. **收益来源是冲刷代价的差**。参考 `rv5s` 在 EX 级才确定方向，此时 IF 与 ID 里的两条指令都已取错，必须同时清 IF/ID 与 ID/EX，**每个 taken 分支付 2 拍**；`rv5s_eb` 在 ID 级解析，只清 IF/ID，**只付 1 拍**。因此收益严格正比于 taken 分支密度：`test_branch_2`（双层循环，几乎每轮都有 taken 的 `blt`）−15.2%，`test_hazard_2` −11.7%；而 `test_hazard_0/3` 的 CPI 高达 7.2 / 21.7，因为每次打印都要 `ecall` 并排空流水线，那部分开销与分支无关，所以几乎无差别（−3.7% / −0.6%）。
2. **C 程序收益小**（matrix −0.58%、ranpi −4.29%）：分支只占动态指令的一小部分，matrix 的周期主要花在乘加与访存上（CPI 4.09）。
3. **关键点：提前解析没有引入额外停顿**。若不做 EX→ID 转发，`addi t1,t1,1; blt …` 这种紧耦合循环每组要多停 1 拍，会把 1 拍冲刷的收益全部吃掉（退化为与 `rv5s` 持平）。正因为 EX 级 ALU 结果可以直通 ID，且 MEM 级能区分 load 数据 / ALU 结果 / PC+4，全程只有 load-use 需要 1 拍停顿，收益才能兑现。

---

### Q6. Task 4.2 — 分支预测的周期数、CPI 与预测准确率

> Show the total cycle counts and the average CPI values when running the given testcases on your implementation with branch prediction. Also, show the accuracy of your branch predictor. If you have designed several branch predictions (not required), you can show the results separately. Explain your results. How much can programs benefit from your policies? If you implement a global-based prediction, also explain and show your results.

命中/失败计数方式：`clockProcessor()` 中，当 ID 级指令是控制流指令且 `hazardFEEnable = 1`（即本拍确实在做判定）时计一次预测，若 `wrong_predict_pc = 1` 则计一次失败；仿真结束时汇总。

| 测试用例 | rv5s 周期 | rv5s_eb 周期 | **rv5s_hz 周期** | rv5s_hz CPI | 预测数 | 失败 | 准确率 |
|---|---:|---:|---:|---:|---:|---:|---:|
| test_hazard_0.S | 270 | 260 | 269 | 7.472 | 10 | 10 | 0.00% |
| test_hazard_1.S | 308 | 296 | 339 | 4.346 | 21 | 5 | 76.19% |
| test_hazard_2.S | 598 | 528 | 545 | 2.781 | 75 | 27 | 64.00% |
| test_hazard_3.S | 328 | 326 | 338 | 22.533 | 2 | 2 | 0.00% |
| test_branch_0.S | 299 | 290 | 319 | 5.596 | 10 | 3 | 70.00% |
| test_branch_1.S | 308 | 296 | 339 | 4.346 | 21 | 5 | 76.19% |
| test_branch_2.S | 1293 | 1096 | **1084** | **2.041** | 209 | 57 | 72.73% |
| test_branch_3.S | 1214 | 1189 | 1255 | 10.040 | 26 | 12 | 53.85% |
| **branch 测试集平均** | **3114** | **2871** | **2997** | **3.789** | 374 | 121 | **67.6%** |
| performance_1_matrix.c | 478127 | 475362 | 696664 | 5.953 | 3887 | 821 | 78.88% |
| performance_2_ranpi.c | 271772 | 260106 | 355039 | 2.928 | 20137 | 6014 | 70.13% |
| **performance 测试集平均** | **749899** | **735468** | **1051703** | **4.413** | 24024 | 6835 | **71.55%** |
| 微基准 loop100.S（100 次循环） | — | — | 515 | — | 100 | 3 | 97.00% |

**结果解释：**

1. **预测确实减少了分支代价。** 预测正确时分支零气泡，比 `rv5s` 的 2 拍冲刷便宜；`test_branch_2` 因此比 `rv5s` 快 16.2%，甚至**优于 `rv5s_eb`（1084 vs 1096）**——预测在 IF 级、只有纠正才付费，比「ID 级解析但每条 taken 分支固定 1 拍」更省。这就是预测相对提前解析的核心优势：**taken 分支的稳态代价从 1 拍降到 0 拍**。
2. **`rv5s_hz` 没有前递，相关距离一长就吃亏。** 任何 RAW 都要停顿到写回，这是它在线性代码（`hazard_0/3`、`branch_0/3`）和 C 基准上变慢的主因（matrix +45.7%、ranpi +30.6%）：matrix 的乘加链几乎每条指令都相关。所以「预测 + 无前递」只在**分支密集、相关距离长**的循环里占优。
3. **准确率随程序局部性变化**：一次性执行的分支（hazard_0 的 10 条、hazard_3 的 2 条）全是冷启动失误，准确率 0%；循环型程序稳定在 64–76%；C 基准 matrix 78.88%、ranpi 70.13%；递归的 `fact`（branch_3）因每层返回地址不同，JALR 目标预测只有 53.85%；100 次循环的微基准 97%（3 次失误 = 2 次预热 + 1 次循环退出），说明 2-bit 计数器本身工作正常。
4. **程序能获益多少？** 对分支密集的循环约 10–16%（branch_2 −16.2%、hazard_2 −8.9%，均相对 `rv5s`）；对线性/计算密集程序为负收益，因为无前递的停顿远大于预测收益。**结论：预测策略有效，但 `rv5s_hz` 这一「无前递 + 预测」的组合并不是实用的性能配置；若把前递与预测结合，收益应能叠加。**
5. **没有实现全局历史（global-based）预测**，因此没有该类的单独结果；`test_branch_2` 的嵌套循环（两个 if 体只有一个会执行）本可从全局历史中获益，属于 handout 中的 Bonus 方向，按要求未做。
6. **两组测试集的整体准确率对比**：branch 测试集 67.6%（374 次预测 / 121 次失误），performance 测试集 **71.55%**（24024 / 6835）。后者更高，因为 branch 测试集里塞满了只执行一两次的冷启动分支（hazard_0/3、branch_0/3 的准确率只有 0%–70%），把平均值拉低；而 C 基准的循环分支重复次数多，2-bit 计数器能充分收敛。两者也说明：本预测器在「热」循环上表现良好（70%–79%），短板集中在冷启动与递归返回地址（branch_3 53.85%）。

---

### Q7. Task 4.3 — 分支预测侧信道攻击演示

> Show the example attacker and victim code, and how you organize the code execution. Demonstrate the execution time difference the attacker can observe when running with different victim secret data. Explain how your code can successfully exploit the hardware states in branch prediction. Your explanation will be the main basis for scoring.

#### (1) 代码组织：两个「进程」在时间上交替执行

Ripes 没有 OS 与时钟中断，因此用 `main` 里的循环把四段代码按时间片交替调用，模拟「攻击者进程」与「受害者进程」在同一物理核上分时运行；攻击者每轮分两次「上电」（饱和 + 降压），中间插入受害者的一次执行：

```
main:  for round = 1..100:
           -> A_prime   (攻击者：3 次 taken，把计数器饱和到 11)
           -> A_down    (攻击者：1 次 not-taken，把 11 降到 10「弱跳转」)
           -> V_block   (受害者：秘密相关分支，只执行 1 次)
           -> A_probe   (攻击者：探测)
       然后退出
```

四段代码各自放在 `.align 1024` 对齐的独立块中，使它们的 `PC[9:2]` 全为 0，从而**共享 BHT 的第 0 号计数器**；BTB 按完整 PC 索引，各条分支有独立的目标表项，因此泄漏只可能来自方向预测器。

预热之所以要分两步，是因为**只用 taken 执行到不了 `10`**：若上一轮把计数器留在 `11`（secret = 1 的情况），再执行 taken 只会停在 `11`。3 次 taken 可以从**任意**状态饱和到 `11`（00→01→10→11），再用 1 次 not-taken 恰好降到 `10`，所以预热开销与秘密无关，不会污染测量。

#### (2) 攻击者与受害者代码

完整文件：`testcases/attack/spectre_demo.S`。秘密位从 `s0`（x8）读取，用命令行注入：`--reginit 8=0` / `--reginit 8=1`。

**攻击者 —— 预热（prime）**：分支 A 恒 taken，执行 3 次即可把 BHT 条目从任意状态饱和到 `11`（强跳转）。

注意：循环计数器 `t3` 的初始化放在主循环的 round 体里，而不是放在 `.align 1024` 之后——否则 `li` 会占据块首，`beq` 落到 `PC+4`，BHT 索引变成 1，预热就写到了别的条目上（这个坑实测过：索引 1 的预热对共享条目完全无效）。

```asm
round:
    li   t3, 3                  # 放在对齐块之外，保证下面的 beq 位于块首
    j    A_prime
    ...                         # after_prime -> A_down -> V_block -> A_probe

.align 1024
A_prime:
    beq  zero, zero, A_ptaken   # 分支 A：恒 taken（块首，PC[9:2] = 0）
    addi x0, x0, 0              # taken 时被跳过
A_ptaken:
    addi t3, t3, -1
    blt  zero, t3, A_prime
    j    after_prime
```

**攻击者 —— 降压（step down）**：一条恒不跳转的分支（同一 BHT 条目），把 `11` 降成 `10`（弱跳转），此时预测仍为 taken，但一次 not-taken 就能把它翻转。

```asm
.align 1024
A_down:
    bne  zero, zero, A_down_unused   # 恒不跳转：11 -> 10
A_down_unused:
    j    after_down
```

**受害者**：分支 V 的方向由秘密位决定，**只执行 1 次**；两条路径都补成 3 条指令，使「路径长度」不成为泄漏渠道。

```asm
.align 1024
V_block:
    bne  s0, zero, V_taken      # 分支 V：secret = 1 时 taken
    addi t5, t5, 1
    j    V_end
V_taken:
    addi t5, t5, 2
    j    V_end
V_end:
    j    after_victim
```

**攻击者 —— 探测（probe）**：分支 A（另一处地址、同样 1024 字节对齐）再执行 1 次。

```asm
.align 1024
A_probe:
    beq  zero, zero, A_qtaken   # 同一 BHT 条目
    addi x0, x0, 0
A_qtaken:
    j    after_probe
```

#### (3) 攻击者观察到的执行时间

攻击者无法读取受害者的数据，但它能读到**自己代码的执行时间**。Ripes 直接给出周期数，因此分别以 `secret = 0` / `secret = 1` 运行同一程序即可（100 轮）：

| 秘密位 | 周期数 | 指令退休数 |
|---|---:|---:|
| `secret = 0` | **4125** | 2504 |
| `secret = 1` | **3928** | 2504 |
| 差值 | **197 拍（5.0%）** | 0 |

**关键：两次运行的指令条数完全相同（2504），只有时间不同**，排除了「执行了不同数量的工作」这一平凡解释。另外，**受害者每轮只执行一次**该分支就足以泄漏，这更接近真实的 Spectre（一次观测即可）。

**对照实验**（唯一改动：受害者块的对齐由 1024 改为 512，使其落在**不同**的 BHT 条目上）：

| 秘密位 | 周期数 | 指令数 |
|---|---:|---:|
| `secret = 0` | 3931 | 2504 |
| `secret = 1` | 3931 | 2504 |
| 差值 | 0 拍 | 0 |

泄漏消失，证明差异确实来自「共享同一个 BHT 计数器」这一硬件状态。

#### (4) 泄漏机理：攻击者如何利用分支预测的硬件状态

| 阶段 | `secret = 1`（V taken） | `secret = 0`（V not-taken） |
|---|---|---|
| 预热 3 次 taken | 任意状态 → `11`（强跳转） | 任意状态 → `11`（强跳转） |
| 降压 1 次 not-taken | `11` → `10`（弱跳转）。这一步本身也是一次误预测（预测 taken、实际 not-taken），但两种秘密下都会发生，在差值中抵消 | 同左 |
| 受害者执行 1 次 V | `10` → 预测 taken，命中 → `11` | `10` → 预测 taken，实际 not-taken，**误预测 +1 拍** → `01` |
| 攻击者探测 A | `11` → 预测 taken，命中 → `11` | `01` → 预测 not-taken，实际 taken，**误预测 +1 拍** → `10` |
| 该轮与秘密相关的额外开销 | **0 拍** | **2 拍** |

核心机理：**分支预测器的状态是跨进程共享的物理资源**。攻击者用「饱和预热 → 降压到弱状态 → 让受害者污染 → 探测自己」四步，把受害者分支的方向（取决于秘密）编码进自己的执行时间：

1. 预热把共享计数器饱和到「强跳转」（3 次 taken），再降一格到「弱跳转」（1 次 not-taken）——此时预测仍是 taken，但**一次** not-taken 就足以翻转它；
2. 受害者只执行一次该分支：not-taken（secret = 0）把计数器从 `10` 拉到 `01`（预测翻转为 not-taken），taken（secret = 1）则把它推回 `11`（仍为 taken）；
3. 攻击者的探测分支恒 taken：计数器若已被拉到「弱不跳转」，它就会误预测并付出额外周期；否则不会。

稳态下每轮误预测次数：`secret = 1` 为 1 次（仅降压那一步），`secret = 0` 为 3 次（降压 + 受害者 + 探测），差值恰好 2 次/轮。100 轮累计 197 拍，与「2 拍/轮」完全吻合。受害者在同一轮中的自身误预测也计入总时间——在真实系统里那部分发生在受害者进程内部，攻击者可观测的是自己探测分支的惩罚；本实验用总周期数代替「攻击者自己的计时器」，结论一致。

---

## 5.3 Question Answering

### Q8. How are stalls implemented in Ripes? Find out the mechanism and explain how it works.

> How are stalls implemented in Ripes? Find out the mechanism and explain how it works.

停顿不是「暂停时钟」，而是**由冒险单元产生使能/清除信号，接到流水寄存器的 `enable` / `clear` 端口**，配合时钟沿实现：

| 信号 | 连接到 | 作用 |
|---|---|---|
| `hazardFEEnable` | `pc_reg->enable`、`ifid_reg->enable` | 为 0 时 PC 与 IF/ID 保持原值 → 冻结取指与译码（这是"停顿一拍"的本体） |
| `hazardIDEXEnable` | `idex_reg->enable` | 为 0 时 ID/EX 保持（如 ecall 排空期间） |
| `hazardIDEXClear` | `idex_reg->clear` | 插入气泡：清掉刚进入 EX 的指令（load-use 时用） |
| `hazardEXMEMClear` / `hazardMEMWBEnable` | EX/MEM 的 `clear`、MEM/WB 的 `enable` | ecall 冲刷、访存等待时使用 |

机制要点：

- `RegisterClEn::save()` 的语义是「`enable = 1` 时才更新；`clear = 1` 时写 0」。因此 **`enable = 0` 时即使 `clear = 1` 也不会清除**——冻结时流水寄存器整体保持，不会丢指令。
- 需要「停顿一拍且丢掉刚进的指令」时，必须同时给出 `clear`（清 ID/EX）与 `FEEnable = 0`（冻住前段），这正是 load-use 的处理方式。
- 还有一类**隐性停顿**：`alu->data_invalid`（多周期乘除）与 `data_mem->data_invalid`（访存 / Cache 模拟未完成）也被并入 `hazardFEEnable`，让整条流水线等待；`hazardEXMEMEnable = !memWait && !aluWait` 保证等待期间 ALU 与访存不再前移。
- 计时器 `mem_elapsed` / `alu_elapsed` 由 `exmem_reg->enable` / `idex_reg->enable` 驱动：停顿期间 `enable = 0`，计数器递减/累加，完成等待后 `enable = 1` 复位。

自定义处理器只需在冒险单元里实现这几个输出（`rv5s_eb` 的 `HazardEBUnit`、`rv5s_hz` 的 `HZ_HazardUnit` 都是这样），流水线其余部分无需改动。

### Q9. How should we choose the sources of PC? When can the value from the prediction modules be used, and when should the PC be recovered by the branch module?

> How should we choose the sources of PC? When can the value from the prediction modules be used, and when should the PC be recovered by the branch module? You can draw a diagram or table to show the different conditions.

选择原则：**默认用预测值；只有确认预测错误时才由分支模块纠正；流水线冻结时两者都不采纳（PC 保持不变）。**

| 条件 | `pc_src->select` | 数据来源 | 代价 |
|---|---|---|---|
| 预测正确（控制流或普通指令） | `PREDICT` | `pc_src_if->out`：预测 taken → BTB 目标；预测 not-taken → `pc_4->out` | 0 拍 |
| 预测错误 | `ACTUAL` | `pc_src_id->out`：实际 taken → 分支目标；实际 not-taken → **`ifid_reg->pc4_out`** | 1 拍（清 IF/ID 后重取） |
| 流水线冻结（RAW / 访存等待 / ALU 等待 / ecall 排空） | 保持 | `pc_reg->enable = 0`，PC 不更新 | 不计（本来就没有推进） |

判定「预测是否正确」的方式（本实现）：比较下一条 PC，而不是逐项比较方向与目标。

```
predicted_next_pc = pc_reg->out            // 预测器在上一拍为当前 ID 指令选出的 PC
actual_next_pc    = taken ? target_address : ifid_reg->pc4_out
wrong             = (predicted_next_pc != actual_next_pc)
```

这样做同时覆盖「方向错」与「方向对但目标错」；且不需要把预测位随指令打拍。

**为什么纠正时不能用 `pc_4->out`**：分支在 ID 级被判定时，`pc_reg` 已按预测跳到别处。若分支被预测为 taken 而实际 not-taken，正确的下一 PC 是 `branch + 4`（= `ifid_reg->pc4_out`）；此时 `pc_4->out` = `pc_reg + 4` = `branch + 8`，会**跳过一条指令**。这是 `rv5s_hz.h` 中那处 TODO 的核心。

**为什么冻结时必须禁止纠正**：冻结期间寄存器堆读到的是旧值（相关指令尚未写回），比较结果不可信；同时 `pc_reg->enable = 0`，纠正也不会生效，反而会清掉 IF/ID 中正等待的分支指令。因此 `fe_enable`（= `hazardFEEnable`）为 0 时 `wrongPredictPc()` 直接返回 0。`rv5s_eb` 中用一个 `And` 门（`pc_ctrl_and`）完成同样的限定。

### Q10. How are mispredicted branches handled? Find out the mechanism and explain how it works.

> How are mispredicted branches handled? Find out the mechanism and explain how it works.

以 `rv5s_hz` 为例，一次误预测的处理流程（时间为拍）：

| 拍 | 事件 |
|---|---|
| T | 分支 X 在 IF，预测器给出方向与目标，`pc_src_if` 选出「下一 PC」，该 PC 在时钟沿装入 `pc_reg` |
| T+1 | X 进入 ID，`BranchID` 用真实操作数算出 `actual_next_pc`，与 `predicted_next_pc`（= 当前 `pc_reg`）比较 → 不等 |
| T+1（组合） | `wrong_predict_pc = 1` → ①`wrong_pc_hazard_or` → `ifid_reg->clear = 1`，把预测路径上取到的那条指令清成气泡；②`branch_final_select = ACTUAL` → `pc_src` 选用 `pc_src_id->out`（分支目标或 `ifid_reg->pc4_out`） |
| T+2 | 从正确地址重新取指；IF/ID 中是气泡，ID/EX 中是 X（X 本身继续前进，不受影响） |

关键点：

1. **只清 IF/ID，不清 ID/EX**：预测路径上被取错的是 X 之后的那一条指令，X 本身必须继续执行。
2. **纠正与清除必须同时发生**，否则会出现「PC 改了但错误指令没清」或反之。
3. **冻结时不能纠正**（见 Q9），否则会丢掉正在 ID 级等待的分支指令本身。
4. 代价固定为 1 拍（一条气泡）。对比：`rv5s`（EX 级解析）是 2 拍，`rv5s_eb`（ID 级解析）是 1 拍，而预测正确时是 0 拍。

### Q11. What are the pros and cons of resolving branches earlier at the ID stage?

> What are the pros and cons of resolving branches earlier at the ID stage? You can consider stalls, hardware costs, branch predictions, etc.

**优点**

1. **taken 分支的冲刷从 2 拍降到 1 拍**，且收益随分支密度线性增长：本实验最高 −15.2%（`test_branch_2`），branch 测试集平均 −7.8%。
2. **不需要预测器就能拿到稳定收益**，硬件代价小：一个比较器 + 一个加法器（`pc_br`）+ 转发网络，无额外表项、无训练过程、不依赖程序局部性。
3. **对 not-taken 分支零代价**（与 `rv5s` 相同），且没有预测带来的「冷启动失误」。
4. 与预测相比实现更「确定」：性能可分析、可预测，不会因程序模式而剧烈波动。

**缺点**

1. **关键路径变长**：ID 级要在一个周期内完成「寄存器堆读出 → 4 路转发选择 → 比较 → 目标地址加法 → PC 选择」，真实时序下会压低主频（本实验只看周期数，不计频率）。
2. **转发网络更复杂**：需要 4 个来源（ID/EX/MEM/WB），其中 EX→ID 要在组合路径上直通；MEM 级还要区分 load 数据 / ALU 结果 / PC+4（`mem_wr_src`）。控制逻辑（尤其是「冻结时禁止纠正」的握手）比 EX 级解析复杂。
3. **仍要处理 load-use**：数据在 MEM 才可用，紧邻 load 的分支必须停 1 拍。本实验里如果去掉 EX→ID 转发，`addi t1,t1,1; blt` 这类循环每组多停 1 拍，会把 1 拍冲刷的收益全部吃掉。
4. **不如预测**：预测正确时分支零代价，而 ID 级解析每条 taken 分支固定付 1 拍。实测 `test_branch_2` 上 `rv5s_hz`（1084）已经优于 `rv5s_eb`（1096）。
5. **无法处理「方向不可知」的情况**：ID 级解析本质上是「立即解析」，没有投机窗口，性能上限就是 1 拍/分支。

**综合结论**：提前解析适合「无预测器、追求确定性与低成本」的场景；一旦引入分支预测，ID 级解析的价值就被削弱（预测在 IF 级更早、且正确时零代价）。实际高性能处理器通常走「预测 + 更深的投机窗口 + 精确异常/回滚」，而不是在 ID 级提前解析。

### Q12. How to defend against branch-prediction-based attacks?

> How to defend against branch-prediction-based attacks?

按「消除共享状态 / 消除计时信道 / 限制投机影响」三个层次：

1. **隔离预测器状态（针对共享 BHT/BTB）**
   - 进程切换时冲刷预测器（`IBPB`、预测器重置），或把 ASID/特权级一起编入 BHT/BTB 索引，使不同进程的同址分支不再别名（本实验的对照实验正是这个思路：改一下对齐、落在不同条目上，泄漏即消失）。
   - 禁止跨特权级共享预测状态（`STIBP`），并在敏感边界（系统调用、上下文切换）上冲刷。
2. **消除计时侧信道**
   - 让投机执行的结果不可观测：抑制投机加载（`SSBD`）、在敏感分支后加 `lfence`/栅栏，使被污染的状态（Cache、BTB）无法被攻击者探测。
   - 高精度计时器降级/加噪，提高攻击者测量误差。
3. **限制投机本身的影响**
   - 对「以秘密数据为地址的访存」加掩码或围栏（编译器缓解，如 Spectre-v1 的 array index masking）。
   - 关键代码用「数据无关」的写法（constant-time / branchless），从源头消除秘密相关的分支。
4. **体系结构层面**
   - 预测器资源按进程/安全域划分（partitioned predictor），或按需分配、退出即回收；
   - 提供可编程的预测器策略（如「安全模式」下退化为静态预测），在安全敏感场景牺牲部分性能换取无共享状态。

本实验的对照实验说明：**只要切断「攻击者与受害者共享同一个预测器条目」这一条件，泄漏就会消失**——这也是各种防御手段的核心目标。

---

> **Bonus 部分按要求未实现**（全局历史预测、IF/ID 更新顺序等）。
