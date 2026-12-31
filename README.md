# MathModules

MathModules 按给定的符号规则分析证明所需的前提。输入已知条件和目标后，程序从目标反向查找候选路线，列出每条路线尚缺的条件和明确受阻的条件。

## 输入与结果

| 功能 | 输出 |
| --- | --- |
| 前提分析 | `missing` 列出待补条件，`blocked` 列出受阻条件。 |
| 共同对象检查 | `joint_bindings` 列出同时满足约束的对象绑定，用于检查多项条件是否指向同一对象。 |
| 样本筛选 | 从给定样本中筛选候选关系，保留通过指定检验的候选。样本外结论仍需证明。 |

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

## 结果解释

缺口结论仅限当前路线，仍需核对前提和规则。程序没有找到共同绑定，也不能据此断定数学上不存在这样的对象。

更多说明见 [进阶用法](GUIDE.md)。记录与反例管理可看 [MathAtlas](https://github.com/QingCaiA/math-atlas)，版本化依据追溯可看 [AgentAtlas](https://github.com/QingCaiA/AgentAtlas)。
