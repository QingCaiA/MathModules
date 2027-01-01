# MathModules

MathModules 分析证明所需的前提。规划证明时，程序按给定的符号规则从目标反查候选路线。复核已有证明时，可以读取 Lean 调用扫描和逐项注释，区分本步补齐的前提与直接转交的假设。

## 输入与结果

| 功能 | 输出 |
| --- | --- |
| 前提分析 | `missing` 列出待补条件，`blocked` 列出受阻条件。 |
| 共同对象检查 | `joint_bindings` 列出同时满足约束的对象绑定，用于检查多项条件是否指向同一对象。 |
| 样本筛选 | 从给定样本中筛选候选关系，保留通过指定检验的候选。样本外结论仍需证明。 |
| 调用复核 | 按调用者、工具、应用序号和证明形参位置逐项核对，区分补齐、特化、保留和展开后的输入。 |

结果只适用于输入的数据和已编码的规则。`complete` 为真只表示当前联合试算在所给规则下得到满足。Python 程序不执行 Lean，试算不能替代数学证明。

[规则检索与输入格式](GUIDE.md) · [共同对象输入文件](examples/joint.json)

## 快速开始

内置演示使用 Python 3.11 或更高版本的标准库，在本地运行，无需大模型账号或 Lean。

```bash
git clone https://github.com/QingCaiA/MathModules.git
cd MathModules
```

默认演示以“自映射 `f` 是双射”为目标。已知 `f` 是单射，程序对比加入集合有限这一条件前后的分析结果。

```bash
python -X utf8 demo.py
```

| 已知条件 | 这条路线的结果 |
| --- | --- |
| 自映射、单射 | 还缺 `finite A` |
| 自映射、单射、集合有限 | 没有缺口 |

### 共同对象检查

在 [共同对象示例](examples/joint.json) 中，已知 `a` 是红色的，`b` 是圆形的。两个条件分别有对象满足，但还无法确认有同一个对象既红又圆。此时 `witness_conflict` 为 `true`。

```bash
python -X utf8 demo.py examples/joint.json
```

新建 `private/`，复制 `examples/joint.json` 到 `private/my-goal.json` 并编辑副本，在 `given` 中再加 `"round a"`，即 `["red a", "round b", "round a"]`。重新运行后，冲突标志应变为 `false`。

```bash
python -X utf8 demo.py private/my-goal.json
```

也可参考 `examples/` 中的 `finite.json` 等文件。`given` 填已知条件，`goals` 填待查目标，`types` 声明对象类型。

## 复核已有证明

仓库附带[扫描记录](data/premise_scan.json)和[逐项注释](data/premise_review.json)，可直接离线读取，无需安装 Lean。

```bash
python -X utf8 premise_audit.py --compact
python -X utf8 premise_audit.py --mode shared --compact
python -X utf8 premise_audit.py --mode boundaries
```

三条命令分别汇总前提、对照同一工具的多次应用、查看反例的适用范围。直接转交的局部假设和部分应用中尚未传入的前提都归入保留项。本步补齐的数量不能用来推断整条定理减少了多少假设。

## 结果解释

缺口结论仅限当前路线，仍需核对前提和规则。程序没有找到共同绑定，也不能据此断定数学上不存在这样的对象。

更多说明见 [进阶用法](GUIDE.md)。记录与反例管理可看 [MathAtlas](https://github.com/QingCaiA/math-atlas)，版本化依据追溯可看 [AgentAtlas](https://github.com/QingCaiA/AgentAtlas)。
