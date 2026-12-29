# MathAtlas 进阶指南

跑过 `demo.py` 后，可以在当前项目目录继续查询示例卡片、整理自己的卡片并重建本地知识库。

## 查询示例记录

依次执行下面三条命令，分别查看 `A-DEMO` 的完整记录、检索包含“单射”的正文片段，以及查看关系图（初始状态下没有边）。

```bash
python -X utf8 atlas.py detail A-DEMO
python -X utf8 atlas.py docs 单射
python -X utf8 atlas.py graph A-DEMO
```

## 编写自己的卡片

先打开 [卡片样例](examples/card.json) 对照字段。`sources` 至少填写一个文件，路径可相对 JSON 卡片或写成绝对路径。支持 UTF-8 的 `.md`、`.txt`、`.tex`、`.csv` 和 `.lean`。`roots` 可选填专门存放可信 Lean 文件的目录。PDF 能保存副本但不会提取文本。

若记录反例，其 `source` 必须列在 `sources` 中，`line` 从 1 开始计数。新建编号不可重复，修订时请分配新的大写 `A-` 编号，在 `parents` 填写旧编号，并用 `parent_basis` 说明继承的内容。

## 重建库与快照

登记时会把卡片副本保存在 `vault/additions/`。重建时以库内卡片和当前原件为准，修改登记时传入的 JSON 文件不会改变库内卡片。重建前请备份 `vault/` 和原件，保留源路径。

```bash
python -X utf8 atlas.py build
```

生成的 `vault/research.db` 是供 AgentAtlas 导入的研究快照。请勿提交任何私有目录到版本库。

## 隐私与可选组件

默认建库和演示不会导入 Codex 对话，也没有自动云摘要服务。只有显式执行 `python -X utf8 atlas.py sync --include-chats` 才会尝试读取本地 Codex 对话。这一功能与 AgentAtlas 的同名 `sync` 含义不同，并依赖特定本地数据库结构。过滤规则可能漏掉敏感内容。`vault/index.html` 也可能包含原文片段与本地路径，请勿对外分享。

检索已登记的 Lean 声明可用 `python -X utf8 atlas.py lean 名称`。名称命中只给出源码位置，不能替代证明检查。

如需接入 `atlas_mcp.py`，需要另外安装 `mcp` 与 `pydantic`，并仅连接可信客户端，因为客户端可能获得检索片段。

[返回首页](README.md)
