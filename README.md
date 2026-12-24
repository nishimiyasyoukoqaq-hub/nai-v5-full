# NAI V5 Full 提示词双技能

**公开版 v1.2.0 · 2026-12-24 · Codex · 中文说明 / 英文提示词**

用一句话描述想画的瞬间，先确定构图、动作与光线，再得到可分别复制的 NovelAI Diffusion V5 Full 提示词。也可以只要构思、调整一处动作，或从已有草稿开始。默认在对话中交付，不调用作图服务。

**首次加载 Skill 时，画风串、画师串和质量词默认留空，可按需提交，也可直接跳过。**

[快速开始](快速开始.md) · **[添加自己的预设与个人素材库](nai-v5-full/references/profile.md)** · [构思入口](visual-concept/SKILL.md) · [写词入口](nai-v5-full/SKILL.md) · [四份完整示范](nai-v5-full/references/examples.md) · [脚本用法](nai-v5-full/references/library.md)

## 这版能做什么

- **个人资料分开存放**。默认可直接写稿。可保存自己的预设，收藏参考正文、人物串和笔记，按关键词、分组或编号取用。普通写稿不检索个人素材，也不自动记录历史。
- **核词和排版**。提供 SQLite 离线索引、`--spec` 输入和 `--json-out` 输出。支持带句点及数字的正式名称，区分加权标签与英文句号。多人稿可核对角色名、编号、动作归属和复述，疑点只作提醒。

- **漫画分镜**。先定阅读顺序和镜头，再选整页、分组或逐格转写。支持按角色分栏和按局部出场拆框。见[漫画导演](visual-concept/references/storyboard.md)与[四格示例](nai-v5-full/references/comics.md#example)。
- **美术设计**。按需处理[明暗与混光](nai-v5-full/references/lighting.md#mixed)、[雨窗与倒影](nai-v5-full/references/optics.md)、[复杂动作](nai-v5-full/references/action.md)、[机位与尺度](nai-v5-full/references/composition.md#canvas)及[系列作品](visual-concept/references/series.md)。日常单幅无需逐项展开。
- **开箱即用**。随包保留离线 Tag 库及 Launcher 补充库。四项预设默认留空。示例用于展示格式，未附私人素材库、原始截图或个人配置。

## 安装

1. 解压整个 ZIP。保留本包中的许可、声明和来源文件。
2. 将 `visual-concept` 和 `nai-v5-full` 两个文件夹并排放进 Codex 能发现的技能目录。个人安装可用 `~/.agents/skills/`，也可以只放在当前项目的 `.agents/skills/`。同名旧版请先备份，避免同时启用两份。详见 [Codex 官方技能指南](https://developers.openai.com/codex/skills/)。
3. 在 Codex 新对话输入下面的例子。如果技能选择器里没有出现两个名称，检查目录层级，必要时重启客户端。

```text
.agents/skills/
├── visual-concept/
│   ├── SKILL.md
│   └── references/
└── nai-v5-full/
    ├── SKILL.md
    ├── assets/
    ├── references/
    ├── scripts/
    └── tests/
```

在 Windows 中，资源管理器地址栏可使用 `%USERPROFILE%\.agents\skills`。两个 `SKILL.md` 各自在自己的目录中。把整个项目再套在 `nai-v5-full` 下面可能导致识别失败。

## 先试一张

> $nai-v5-full 雨后最后一班电车。站台上只剩一把还在滴水的透明伞。横版，风景为主，材质开。先给构图和配色，再写完整提示词。跳过个人预设，不联网。

默认方图 1024 × 1024。可用“横版”“竖版”或“横版再加宽两格”。每格 64 像素，在面积上限内调整另一边。完整稿最后给出一组尺寸。

| 你想做的事 | 可以这样说 |
|---|---|
| 先看分镜 | `$visual-concept 两个陌生人在站台反复让路，画成无字四格。先给分镜。` |
| 按页写词 | `$nai-v5-full 把这份分镜写成一页，按出场拆框，保留无字设计。` |
| 换题材保留画风 | `只借原来的纸张质感和冷暖关系，改成一组无字航海海报。` |
| 只听创意 | `$visual-concept 想一张极简海报，只讲构思，不写英文提示词。` |
| 只解决某个难点 | `只参考机位与场景、光影。不要换掉我的人物动作。` |
| 跳过构思参考 | `这次直接自由发挥，不读构思参考库。` |
| 保留原稿 | `只把背景改成雨夜，其他部分保持原样。` |
| 控制材质 | `材质关，只保留玻璃伞柄这个指定细节。` |
| 限定输出 | `只交付正负面原串，不要解说。` |

## 个人预设

四项都可以空着。你可以长期保存质量词、画风、画师串和通用负面，也可以只在当前请求提供。明确要求保存时，脚本在当前用户主目录的 `.nai-v5-full` 下写入 UTF-8 JSON。每次排版的微调不会改动配置。普通查词和零配置写稿不需要创建配置文件。

- 已有预设时，画风嵌入通用词末尾、复述行之前。画师串只输出你提供的内容。未填的栏位直接省略。
- 通用负面简称 UC。默认只移除明确冲突的条目。若指定锁定 UC，则保留底版并提示可能的冲突。
- 临时体验可以直接说“这次不用已保存预设，也不要保存”。命令行对应 `--no-presets`。配置和上一份备份为明文，保管好这两份文件。对话中提供的内容也会进入当前客户端会话。
- 从旧版升级前，先读[迁移与恢复](快速开始.md#upgrade)。旧版留在安装目录的个人内容不随本包分发，也不会自动导入。

## 建立自己的素材库

无需编辑技能文件。可以先告诉 Codex “将上一稿正文加入我的个人素材库，编号 SEA01，标题《海岸》，只存场景和人物串”。下次说 “参考 SEA01 的海岸线构图，换成夜景”。收藏与预设互相独立。

使用本机文件时可导入纯文本、JSON 或 JSONL。详细步骤见[个人预设和素材库](nai-v5-full/references/profile.md)，包括图片文件名关联、备份和恢复。日常写稿不要求准备这些文件。

## 环境与范围

本地脚本需要 Python 3.9 或更高版本，只用标准库。无需安装 Launcher，无需提供 NovelAI 密钥。客户端需要能读文件并运行 Python 才能自动核词和排版。当前发行包不包含客户端、出图账号或生成额度。

`lookup.py` 和 `finish.py` 不主动联网。随包词库是离线快照，命中代表本地有记录，无法保证当前在线补全、训练覆盖或实际出图效果。依据请求核实陌生角色时，具备浏览能力的客户端可能会搜索公开资料。希望完全跳过搜索可说明“不联网”。

词表同时收录角色、画师、作品和一般标签，原始合并库包含 e621 分类及成人相关词条。默认写稿的 `--v5` 范围排除 e621 分区。离线查词不提供内容分级过滤。

## 鸣谢与许可

本版新增的美术设计方法来自 B 站 UP 主陆玹玙，已征得本人同意。相关方法见 [Luxvanyu / prompt-craft](https://github.com/Luxvanyu/prompt-craft)。漫画分镜与转写参考 Miint-Sunny 的 `nai5-comic-storyboard` 和 `nai5-comic-writing`。

本项目的摄影经验参考自 B 站 UP 主 [LINXIAO临砸](https://space.bilibili.com/305245513)（UID 305245513）。

本项目是基于 [Miint-Sunny/nai5-prompting](https://github.com/Miint-Sunny/nai5-prompting) 的独立修改版。技能及本版脚本按 [GPL-3.0-only](LICENSE) 分发。第三方材料与词库来源见 [NOTICE](NOTICE) 和[第三方声明](THIRD_PARTY_NOTICES.md)。本项目与 NovelAI、OpenAI 及上游作者无官方隶属关系。
