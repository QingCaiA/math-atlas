# MathAtlas

MathAtlas 把研究结论、适用范围、反例和原件放在一起，方便下次按编号找回。

整理研究笔记时，结论往往还记得，适用的前提和反例却散落在旧文件里。比如有限集合 `A` 到自身的单射 `f` 一定是双射，去掉有限性后，非负整数上的 `n ↦ n+1` 仍是单射，却漏掉了 `0`。

## 跑通内置示例

示例只需 Python 3.11+ 标准库和带 FTS5 trigram 的 SQLite，本地运行，无需大模型账号或 Lean。克隆后进入项目目录。

```bash
git clone https://github.com/QingCaiA/math-atlas.git
cd math-atlas
```

运行演示，它会在本地 `vault/` 建库并登记 `A-DEMO`。结束后可打开 `vault/index.html` 浏览索引。

```bash
python -X utf8 demo.py
```

查看研究摘要和适用范围，再看对应的反例记录。

```bash
python -X utf8 atlas.py prep A-DEMO --compact
python -X utf8 atlas.py cases A-DEMO
```

在第一条输出里找 `limits`，再看第二条反例的适用范围。反例只否定去掉有限性后的断言。

![MathAtlas 演示记录中的结论、适用边界和核验记录](docs/demo.png)

## 录入自己的卡片

刚克隆仓库时，想从空库开始可以跳过演示，运行下面的命令。已有记录时，这条命令会重建索引，保留登记。

```bash
python -X utf8 atlas.py build
```

1. 新建 `private/`，将自己的报告放进去。这个目录已被 Git 忽略。
2. 把 [示例卡片](examples/card.json) 复制成 `private/my-card.json`。换一个以 `A-` 开头的大写编号，改写各字段，在 `sources` 里填相对卡片的报告路径。
3. 有反例时，更新 `examples` 中的编号、内容、`source` 和行号。没有就删去整个 `examples` 字段。

先校验卡片和路径。

```bash
python -X utf8 register.py private/my-card.json --check
```

确认无误再登记。

```bash
python -X utf8 register.py private/my-card.json
```

请保护 `vault/` 并把个人报告与卡片留在 `private/`，不要上传这些本地数据。

[进阶用法](GUIDE.md) · 用 [AgentAtlas](https://github.com/QingCaiA/AgentAtlas) 追溯原文版本 · 用 [MathModules](https://github.com/QingCaiA/MathModules) 反查缺少的前提
