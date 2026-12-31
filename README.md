# MathAtlas

MathAtlas 在本地管理数学研究资料。每项研究都有独立编号，结论、适用范围和来源文件保存在同一条记录中。反例可以关联到原文的具体行，修订记录可以注明继承了哪些结果。

## 检索与核对

- **按编号查询**　查看研究摘要、条件、反例和记录间的关系。
- **按正文检索**　在已索引的文本中定位相关段落。PDF 可以保存副本，系统不提取其中的正文。
- **按 Lean 声明查询**　按名称定位已登记声明所在的源码。名称命中只给出位置，不能替代证明检查。

[进阶用法](GUIDE.md) · [卡片格式](examples/card.json)

## 快速开始

需要 Python 3.11 或更高版本，以及支持 FTS5 trigram 的 SQLite。内置演示使用 Python 标准库，在本地运行，无需大模型账号或 Lean。

```bash
git clone https://github.com/QingCaiA/math-atlas.git
cd math-atlas
```

以下命令会在本地 `vault/` 建库并登记 `A-DEMO`。结束后可打开 `vault/index.html` 浏览索引。

```bash
python -X utf8 demo.py
```

查看研究摘要和适用范围，再看对应的反例记录。

```bash
python -X utf8 atlas.py prep A-DEMO --compact
python -X utf8 atlas.py cases A-DEMO
```

第一条命令返回的 `limits` 字段列出适用条件。第二条命令列出反例及其适用范围。演示记录讨论有限集合到自身的单射必为双射。非负整数上的后继映射漏掉了 0，只否定去掉有限性后的断言。

![MathAtlas 演示记录中的结论、适用边界和核验记录](docs/demo.png)

## 录入自己的卡片

新库可以跳过演示，直接运行建库命令。已有记录时，命令会重建索引并保留登记。重建前请备份资料库和原件。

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
