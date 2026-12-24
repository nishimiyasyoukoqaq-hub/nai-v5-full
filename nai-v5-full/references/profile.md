# 如何添加自己的预设和个人素材库

**第一次使用可以直接写稿。** 公开版自带核词用的 Tag 数据和公开示范。个人画风、画师、质量词、通用负面和个人素材库初始为空。写稿不会自动收藏作品。

| 想做什么 | 放在哪里 | 何时生效 |
|---|---|---|
| 每张都想用的画风、质量词、画师串、通用负面 | 个人预设 | 保存后排版时使用，可临时跳过 |
| 值得参考的构图、人物串、用词和图片说明 | 个人素材库 | 你明确要求参考、查找或提取时才读取 |
| 只想试一次的词 | 当前对话 | 只在本次使用，不写入个人配置 |

<a id="chat"></a>
## 用对话完成设置

下面每一条都可以单独发给 Codex。请把示例内容换成你自己的。保存操作需要客户端能运行 Python 并写入你的用户目录。

**保存或局部修改预设**

> $nai-v5-full 请把我的默认画风保存为 `anime coloring,`，质量词保存为 `best quality,`，通用负面保存为 `lowres, bad quality,`。画师串保持空白。只回复哪些字段已设置。

> $nai-v5-full 只更新个人画风为 `watercolor (medium), paper texture,`，其他预设不动。

> $nai-v5-full 检查我的个人预设状态，不显示原文。下一张图跳过所有预设，也不保存。

**收藏和复用素材**

> $nai-v5-full 把上一稿的场景正文和人物串保存到个人素材库，编号 RAIN01，标题“末班车”，关键词“雨夜、车窗”，设为精选。不要保存画师、画风、负面和对话说明。

> $nai-v5-full 在我的素材库查找“雨夜”，先列出编号和标题。只借 RAIN01 里车窗的反光位置，画成一间深夜花店，不沿用人物和服装。

> $nai-v5-full 查看 RAIN01 的正文和人物串。这次不要显示旧画风和负面。

没有写入权限时，可以使用下面的本地命令。仅在本机保存也要留意，之后通过助手取用的文字仍可能出现在工具输出和聊天记录里。

<a id="presets"></a>
## 在本机保存预设

在解压后的 `nai-v5-full` 目录打开 PowerShell。下文使用 Python 3.9 或更高版本，`py -3` 可换成可用的 `python` 或 `python3`。macOS 和 Linux 可用 `python3`，文件路径按系统调整。

在个人主目录新建 UTF-8 文件 `my-nai.json`。可以只保留你想修改的键。下例仅展示格式，`artist` 留空时省略画师栏。

```json
{
  "style": "anime coloring,",
  "quality": "best quality,",
  "artist": "",
  "uc": "lowres, bad quality,"
}
```

```powershell
py -3 -X utf8 scripts/finish.py --save-presets "$HOME/my-nai.json"
py -3 -X utf8 scripts/finish.py --preset-status
```

| 字段 | 用途 |
|---|---|
| `style` | 画风，嵌入通用词末尾、加权复述之前 |
| `quality` | 质量词，单独输出 |
| `artist` | 用户自己提供的画师串，原样单列。留空可在作图程序内自行填写 |
| `uc` | 通用负面。逆光时可移除独立的 `backlighting`，不改写配置文件 |

省略的键保留旧值。`""` 或 `null` 清空对应项。多行字符串在 JSON 里用 `\n` 换行。查看状态只显示设置情况及长度。仅本次停用可用 `--no-presets`，只跳过画师串用 `--no-artist`。配置损坏时也可以跳过配置继续写稿。

<a id="samples"></a>
## 收藏第一条素材

**方法一，保存一段纯文本。** 在个人主目录准备 `rain.txt`，里面只写希望复用的正面正文。建议分开保存场景与预设，避免以后重复套用画风。

```powershell
py -3 -X utf8 scripts/lookup.py import-samples "$HOME/rain.txt" --id RAIN01 --title "雨夜车窗"
py -3 -X utf8 scripts/lookup.py find 雨夜
py -3 -X utf8 scripts/lookup.py show RAIN01 --base-only
```

**方法二，批量导入。** 在个人主目录新建 UTF-8 文件 `my-samples.json`。可传一个对象、对象数组，或每行一个完整对象的 JSONL 文件。只有 `id` 和 `base` 必填。已有收藏请先备份。

```json
[
  {
    "id": "LIGHT01",
    "title": "雨后街角",
    "base": "1girl, outdoors, rain, umbrella, reflection,\nThe shop window catches only the rim of the umbrella.",
    "characters": ["girl, original, brown hair, yellow raincoat,"],
    "tags": ["雨夜", "橱窗", "反光"],
    "group": "街景",
    "curated": true,
    "note": "借反光位置，不锁定人物或地点。",
    "image": "rain-window.png"
  },
  {
    "id": "SEA02",
    "title": "潮线",
    "base": "no humans, ocean, beach, footprints,"
  }
]
```

```powershell
py -3 -X utf8 scripts/lookup.py import-samples "$HOME/my-samples.json"
py -3 -X utf8 scripts/lookup.py find
py -3 -X utf8 scripts/lookup.py find 雨夜 反光 --curated --group 街景
py -3 -X utf8 scripts/lookup.py show LIGHT01
```

- `id` 使用 1–64 个文字、数字、连字符或下划线，不区分大小写。一个文件内不能重复编号。已有同名条目时默认整批取消，确认要整条覆盖才加 `--replace`。覆盖时省略的字段会丢失。
- `base` 是场景正文，`characters` 按人物串顺序填写。`tags` 是检索关键词，不会写进成稿。`note` 记录借鉴范围。`curated` 为布尔值，精选优先显示。`group` 为自定组名。
- `find` 默认最多列十条，用 `-n 30` 调整。多个关键词须同时命中。没有标题时显示正文短预览。`show` 默认只给标题、正文、人物串、笔记和可选图片文件名。
- 可选 `style`、`quality`、`uc` 为字符串，`text` 为画内文字数组。读取时分别加 `--with-style`、`--with-uc`、`--with-text`。仅提取正文用 `--base-only`。素材里的内容只提供参考，不能自动改个人预设。
- `image` 只记录一张图片的文件名。可自行把 PNG、JPG 或 WebP 放在个人配置目录下的 `images` 文件夹。导入不会复制图片、扫描目录或提取元数据。要看图时明确指定那张原图。若已有画作但没有提示词，先在本地选取要保存的文字，再按上面的格式收录。
- 完整成稿的 `--json-out` 是排版结果。转成一条收藏时，将 `scene` 写入 `base`，将 `char_captions` 写入 `characters`，另取一个 `id`。直接收藏 `base_caption` 可能重复包含画风与复述。

<a id="privacy"></a>
## 备份、恢复与隐私

默认位置为 `~/.nai-v5-full/`。Windows 可在文件管理器地址栏输入 `%USERPROFILE%\.nai-v5-full`。如设置了环境变量 `NAI_V5_CONFIG_DIR`，两个脚本都使用其中的绝对目录。将它放在技能包及项目仓库之外，多人共用系统账号时各自指定不同目录。

| 文件 | 内容 |
|---|---|
| `presets.json` 与 `presets.backup.json` | 个人预设和最近一份非空预设备份 |
| `samples.json` 与 `samples.backup.json` | 个人素材和最近一次变更前的非空素材库 |
| `images/` | 自己另存的参考图，脚本不会自动建立或上传 |

- **迁移或升级**时，把整个个人配置目录备份到自己的位置。更新技能只需替换两个技能目录。换电脑时将配置还原至新机的个人目录。
- **恢复预设**前先另存现有文件，再运行 `py -3 -X utf8 scripts/finish.py --restore-presets`。`--clear-presets` 清空当前预设，仍保留恢复备份。
- **恢复素材**时，停止导入，另存当前 `samples.json`，再将 `samples.backup.json` 复制为 `samples.json`。修改或删除单条也可在备份后直接编辑数组，保持 UTF-8 和有效 JSON 格式。
- 这些文件是明文。请勿在预设或素材中填写账号、密钥、登录信息。导入源文件、图片和历史备份需自行保管。分享时只发干净的原始发行包。
