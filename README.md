# MathModules

MathModules 按给定的规则，从目标反查还缺哪些前提。

有限集合 `A` 到自身的单射 `f` 一定是双射，去掉有限性后，非负整数上的 `n ↦ n+1` 仍为单射却漏掉了 `0`。

## 对照两种输入看输出

示例只需 Python 3.11+ 标准库，本地运行，无需大模型账号或 Lean。克隆后进入项目目录。

```bash
git clone https://github.com/QingCaiA/MathModules.git
cd MathModules
```

运行默认演示，看看补上 `finite A`（集合 A 有限）后会发生什么。

```bash
python -X utf8 demo.py
```

| 已知条件 | 这条路线的结果 |
| --- | --- |
| 自映射、单射 | 还缺 `finite A` |
| 自映射、单射、集合有限 | 没有缺口 |

## 两个条件能落在同一个对象上吗

在 [共同对象示例](examples/joint.json) 中，已知 `a` 是红色的，`b` 是圆形的。两个条件分别有对象满足，但还无法确认有同一个对象既红又圆。此时 `witness_conflict` 为 `true`。

```bash
python -X utf8 demo.py examples/joint.json
```

新建 `private/`，复制 `examples/joint.json` 到 `private/my-goal.json` 并编辑副本，在 `given` 中再加 `"round a"`，即 `["red a", "round b", "round a"]`。重新运行后，冲突标志应变为 `false`。

```bash
python -X utf8 demo.py private/my-goal.json
```

也可参考 `examples/` 中的 `finite.json` 等文件。`given` 填已知条件，`goals` 填待查目标，`types` 声明对象类型。

## 理解试算的边界

它只试算已编码的符号条件，不执行 Lean，所以无缺口也算不上数学证明。缺口结论仅限当前路线，仍需核对前提和规则，找不到共同对象也不能断定数学上不存在。

更多说明见 [进阶用法](GUIDE.md)。记录与反例管理可看 [MathAtlas](https://github.com/QingCaiA/math-atlas)，版本化依据追溯可看 [AgentAtlas](https://github.com/QingCaiA/AgentAtlas)。
