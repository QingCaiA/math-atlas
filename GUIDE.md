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

## 主张与证据

一张研究卡可以包含多个核验范围不同的结论。在 `main_claims` 中为每条结论指定本卡内唯一的 `id`，填写名称 `name`、陈述 `statement`、适用范围 `scope` 和非空的 `evidence` 列表。尚需补充的前提可写在 `remaining`。原有卡片可以继续使用。

每处证据至少填写 `kind`、`source` 和从 1 开始的 `line`。多行引文可加 `end_line`，包含末行。路径必须指向本卡的来源文件或通过 `roots` 收录的 Lean 源码。文件摘要由登记程序生成。

| 类型 | 定位要求 |
| --- | --- |
| `paper`、`finite`、`receipt` | 分别用于书面论证、有限检查和核验记录。行号指向已登记文本的对应说明。 |
| `lean` | 指向可索引的 `theorem` 或 `lemma` 声明首行，同时记录声明名和源码摘要。 |
| `external` | 在文稿中标出引用行，`ref` 指向本卡 `external_refs` 里的条目。引用条目至少填写 `id` 与 `title`。 |

新版演示记录支持按主张编号查询。

```bash
python -X utf8 atlas.py trace A-DEMO --target FINITE
```

`located` 表示已定位，`stale` 表示版本或声明与登记时不符，`missing` 表示快照缺件。查询读取已归档的版本。原文件在磁盘上改动后，重建索引才会反映变化。文稿链接推得的候选位置仍需人工确认。

## 候选方向与证明前提

```bash
python -X utf8 atlas.py ideas --mode all --compact
python -X utf8 atlas.py proofpaths --mode effects --compact
```

候选方向可用 `--mode review` 筛选待复核项。`suspect` 是需要回查后续研究的提示。证明调用可用 `effects` 查看前提记录，`shared` 对照共同调用，`boundaries` 查看反例范围。去掉 `--compact` 可读详细记录。没有对应材料时查询可以为空。

## 重建库与快照

登记时会把卡片副本保存在 `vault/additions/`。重建时以库内卡片和当前原件为准，修改登记时传入的 JSON 文件不会改变库内卡片。重建前请备份 `vault/` 和原件，保留源路径。

```bash
python -X utf8 atlas.py build
```

生成的 `vault/research.db` 是供 AgentAtlas 导入的研究快照。请勿提交任何私有目录到版本库。

## 并发写入与恢复

`register.py` 和 `atlas.py build` 共用本地写入队列。写入进程按取得队号的顺序等待，默认最多等待 600 秒。可用 `--wait` 指定非负有限秒数，设为 0 时只尝试一次。等待超时后，本次命令不会登记卡片或重建索引。取得写锁后的建库、快照替换和页面生成时间另计。

```bash
python -X utf8 atlas.py status
python -X utf8 atlas.py build --wait 120
```

登记前可运行 `python -X utf8 register.py private/my-card.json --check`。预检只核对当前快照和本地资料，不排队，也不预留编号。正式登记会先读取提交的卡片，取得写锁后再校验编号、父项、来源和证据。要立即尝试登记，可使用 `python -X utf8 register.py private/my-card.json --wait 0`。预检和等待选项不能同时使用。

`status` 中的 `writers.active_or_waiting` 是当前持有队号的写入进程数，包含正在写入及排队等待的进程。`writers.publication_pending` 表示存在登记恢复标记，正常写入期间也可能短暂为真。

程序先在临时库中建立索引，再原子替换 `vault/research.db`。如果登记进程在替换前后中断，下一次正式登记或重建会核对快照。替换前中断的卡片不会补入。替换后中断的卡片会在摘要匹配时从快照补回 `vault/additions/`。同编号文件内容冲突时会停止，请保留现场和备份。不要手动删除恢复标记或锁文件。

若返回 `card_error`、`coverage_error` 或 `render_error`，表示新快照已经生效，但卡片副本、统计缓存或本地页面未能完成更新。登记后可用 `atlas.py detail` 加研究编号核对记录，避免重复登记。重建后可用 `atlas.py status` 查看正式库的统计。排除故障后再重建。恢复机制不能代替对资料库和原件的备份。

## 隐私与可选组件

默认建库和演示不会导入 Codex 对话，也没有自动云摘要服务。只有显式执行 `python -X utf8 atlas.py sync --include-chats` 才会尝试读取本地 Codex 对话。这一功能与 AgentAtlas 的同名 `sync` 含义不同，并依赖特定本地数据库结构。过滤规则可能漏掉敏感内容。`vault/index.html` 也可能包含原文片段与本地路径，请勿对外分享。

检索已登记的 Lean 声明可用 `python -X utf8 atlas.py lean 名称`。名称命中只给出源码位置，不能替代证明检查。

如需接入 `atlas_mcp.py`，需要另外安装 `mcp` 与 `pydantic`，并仅连接可信客户端，因为客户端可能获得检索片段。

[返回首页](README.md)
