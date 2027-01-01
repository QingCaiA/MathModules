# MathModules 进阶指南

在当前项目目录中，可以从单射示例入手，逐步体验规则检索、共同对象绑定与样本筛选。

## 理解单射示例与路线输出

打开 [单射示例](examples/finite.json) 查看输入结构，其中 `types` 将 `A` 对应到 `Type`、将 `f` 对应到 `Endo.A`，表示 `f` 从 `A` 映到 `A`。`context` 描述背景，`given` 写已知事实，`goals` 写目标。运行下面命令可查看完整 JSON 输出。

```bash
python -X utf8 demo.py examples/finite.json
```

返回的 `candidates` 里，每条路线都包含 `missing`、`blocked` 和 `complete`。`missing` 列出待补条件，`blocked` 列出明确受阻的条件。`complete` 为真只表示当前联合试算在所给规则下得到满足。

## 检索内置符号规则

使用 `--search` 在内置小型样例索引中查找相关符号规则。返回引用名仅用于定位，不依赖下载完整 Mathlib。

```bash
python -X utf8 demo.py --search 单射
```

## 查看共同对象与线性候选

打开 [共同对象示例](examples/joint.json) 可看到 `slots` 定义，同一个 `?x` 必须始终绑定同一标识，`joint_bindings` 列出同时满足约束的赋值。运行下面命令则会针对给定小整数样本枚举小系数齐次线性等式，通过 `train` 找候选、用 `hold` 筛掉失败项，样本外结论仍未被证明。

```bash
python -X utf8 demo.py examples/linear.json
```

## 复核证明调用

`premise_audit.py` 读取两份 JSON。扫描记录列出证明体中的调用序号和实参，逐项注释说明每个证明形参的分类及理由。以下命令分别查看调用清单和带注释的明细。

```bash
python -X utf8 premise_audit.py --mode calls
python -X utf8 premise_audit.py --scan data/premise_scan.json --review data/premise_review.json
```

| 注释分类 | 汇总字段 | 含义 |
| --- | --- | --- |
| `built` | `discharged` | 本次调用中构造了所需证明。 |
| `special` | `special` | 条件在这次特化后成立。 |
| `kept` | `remaining` | 保留、直接转交或尚未传入。未传入的数量也单列为 `pending`。 |
| `expanded` | `expanded` | 展开后出现的额外输入，单独列出。 |

### 生成扫描与注释模板

可选的 [Lean 扫描器](lean/PremiseScan.lean) 只依赖 Lean。以下命令把教学扫描和待填的注释模板分别输出到终端。需要留存时，请使用本地私有目录和新的文件名。

```bash
lean --run lean/PremiseScan.lean
python -X utf8 premise_audit.py --scan data/premise_scan.json --template
```

处理自己的受信源码时，在扫描器副本中替换教学声明与指定的调用者、工具配对。保存扫描输出，用这份文件替换模板命令中的 `--scan` 路径。对照原证明填写 `slots` 的分类、实参与理由，位置从 1 起算，编号包含数据形参。完成后用 `--scan` 和 `--review` 同时指定这组文件。

扫描只查看指定证明体中的应用，不递归追踪其他声明的证明。程序检查数据摘要、形参位置和注释约束，无法认证材料来源或判定每条人工解释都准确。独立扫描不会自动写入 MathAtlas 或 AgentAtlas 的复核记录。

## 其他模式与 Lean 文件

项目还提供 `bridges`（按规则反查）、`guards`（从布尔样本找条件）以及将二者组合的 `discover` 模式。随附的 [Lean 示例](lean/BridgeExamples.lean) 另需匹配版本的 Mathlib。本次核对使用 Lean 4.19.0 与 [Mathlib 源码版本](https://github.com/leanprover-community/mathlib4/tree/c44e0c8ee63ca166450922a373c7409c5d26b00b)，Python 脚本不会执行它。工具全程只使用本地显式输入，不自带用户研究库或论文全文。

[返回首页](README.md)
