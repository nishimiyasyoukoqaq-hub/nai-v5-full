# 标签核验、预设管理与交付脚本

<a id="identity"></a>
## 角色查证与标签核对

先复用本对话已核实的同一角色与版本。未确认的专名合并查 `character` 和 `copyright`。中文名查 `zh`，同时对照类别、作品和来源。一般不联网，离线 `MISS` 本身不触发网搜。仅在影响身份或还原的关键疑点未解、或用户明确要求查询时，按[主规则](../SKILL.md)的限额查公开资料。禁止联网时仅用已有信息。平时直接查随包离线词库，无需请求云端接口，也不上传私图、提示词或本地词库。

按缺项选用下表，已有证据直接复用。例如用户给了官方立绘、只缺正式标签，就只查别名。只改视线或灯光时沿用同版身份，联网 0 次。换人、改变时期或出现矛盾时只重核受影响的事实。

| 要确定什么 | 怎样核对 | 怎么写 |
|---|---|---|
| 角色身份和版本 | 以原文名和作品名检索制作方、发行方或出版社角色页。核对姓名、所属作品和用户指定时期。中文译名有歧义时比对原文，避免混淆配音演员、同作其他角色和改编版本 | 使用确认过的名称。只确定官方名字时可原样保留为专名，不能声称已找到正式 tag |
| 角色与作品标签 | 查公开 Danbooru 标签页、Wiki 的正式条目和别名指向，确认类别及所属作品，核对用户实际确认的客户端补全。不能由官方拼音推断标签顺序 | 优先用户指定或确认的客户端拼法，其次已核实的正式标签，交付时下划线换空格。公开条目不能证明客户端已收录 |
| 可见特征 | 查看用户指定参考图或官方立绘本身，确认姓名和图像一一对应。群像先定位目标人物。网页只返回文字时，确有必要且仍有额度才打开对应图片 | 仅写辨认清楚的发型、眼部和服装变化，受色光干扰或遮住的部分省略。不要为气质擅自加配饰或改发长 |

用户说“离线没收录，线上可能有”时，若缺口仍在且有额度，自己核对公开来源。达到限额就用已有信息收稿。分清未核到标签、未看见图片和未验证客户端三件事。身份已明确时照常交稿，不把查词任务退还用户。若只改正角色，保留已认可的动作与场景，并清除旧角色残留。

<a id="sources"></a>
## 词库分区、原生词与客户端候选

默认写稿用 `--v5`，一次覆盖 Danbooru 分区、随包 Launcher 补充库、[NovelAI 官方用语](https://docs.novelai.net/en/image/tags/)和单独标记的常用短语。它不查 e621。只核实某个词有没有在随包自动补全记录中出现过，用 `--launcher`。每次查询都在本地离线完成。

| 返回来源 | 能说明什么 | 写稿时怎样用 |
|---|---|---|
| `launcher:autocomplete` | 随包补充库记录过该正式名的在线自动补全候选，包括前缀及全文匹配 | 优先用实际拼法。候选列表里出现过，并不保证模型在所有场景都按它出图 |
| `launcher:related` | 有在线关联记录，尚无直接补全记录 | 可查角色、作品、属性和类别。不能声称已弹出过这个候选 |
| `launcher:ffdkj` | ffdkj 中英词表有记录，当前没有上述两类证据 | 可借中文找正式名。译名可能有歧义或过时，注意同名项及低频拼法 |
| `danbooru`、`e621` | 原始合并快照的正式名或别名 | 优先核对动漫分区。仅见于 e621 的画风、物种和角色词不作默认骨架 |
| `nai:official`、`nai:role` | 官方文档收录的用语或语法、角色栏原生词 | 不虚报帖数。`girl`、`boy` 保留原拼法，人数用 `1girl`、`2girls` 等 |
| `usage:example` | `PHRASE` 为常见构图或光影短语参考 | 仅作短语参考，不能冒充官方标签或直接补全。`GLOSS` 更只提供译名线索 |

- `OK` 看 `cat=` 和 `copy=`。角色应为 `character`，作品应为 `copyright`。旧别名显示 `ALIAS`。新正式名撞到旧别名时，`AMBIGUOUS` 先列原词再列旧映射。按语义选择，例如 `bright background` 表示明亮背景，别随旧映射改成逆光。用户已确认的候选原样优先。
- 同一正式名优先显示直接补全、再看关联、最后看中英表。每项使用所示来源自己的类别和帖数，原快照可单独追溯。`posts` 只表示当时的频次。少于 100 帖会显示 `rarity=low`，同义时优先常用词。角色不能因帖数而换错人。画师类数据只供按需查证，成稿不擅自代填画师串（仅使用用户预填的画师串 或本次明确提供的内容）。
- `MISS` 仅表示本次范围没查到。`SUGGEST` 是另一种可核对的写法，无权把输入原词当作已确认。用户截图或明确确认的真实候选也可使用。已输入的文字、成稿和自动补全返回的词各自区分。普通缺词不触发网搜，改用已知词或短句。
- `--danbooru` 限定原动漫分区和补充库的 0、1、3、4、5 类，保留角色栏原生词。`--snapshot` 回看未补词的原始快照，可搭配 `--danbooru`。不指定范围时含 e621，可按需查 `front view`、`three-quarter view`。`--launcher` 严格限定随包记录中的直接自动补全候选，连别名或原生词也不能绕过这层限制。

按[合并词表分类说明](https://github.com/DraconicDragon/dbr-e621-lists-archive/blob/main/tag-lists/danbooru_e621_merged/README.MD)，e621 分区的 7–15 依次为 general、artist、contributor、copyright、character、species、invalid（13 为空位）、meta、lore。合并快照中共用的正式名可能已经归入主库。

<a id="lookup"></a>
## 怎样查

以当前 `SKILL.md` 所在目录为工作目录，或使用这一份脚本的绝对路径。Windows 优先用 `py -3` 或 `py`，再试 `python` 或可用的 Python 3 解释器（3.9 及以上）。若 Windows 启动器找不到解释器，可以使用当前客户端自带的 Python。脚本只用标准库。PowerShell 通过管道传中文前可设置 `$OutputEncoding = [System.Text.UTF8Encoding]::new($false)`，以 UTF-8 传入草稿，启用 UTF-8 模式可用 `py -X utf8`。查公开资料只在需要时由助手查询，脚本只做本地处理。

```text
py scripts/lookup.py exact --danbooru "looking_at_viewer" "hakurei reimu" touhou girl boy
py scripts/lookup.py search --danbooru "light rays" -n 8
py scripts/lookup.py search --danbooru knee hand -n 8
py scripts/lookup.py search --danbooru "field depth" -n 8
py scripts/lookup.py zh "博丽灵梦"
py scripts/lookup.py exact --launcher "bird's eye view" "worm's eye view" overlighting
py scripts/lookup.py exact --v5 "ultra complexity" "85mm lens" "rim lighting"
py scripts/lookup.py exact --snapshot --danbooru "crepuscular rays"
"1.2::sunlight::, shadow," | py scripts/lookup.py batch --v5 --issues-only -
py scripts/lookup.py guide library#finish fields#uc
py scripts/lookup.py guide examples#二
```

- `guide` 按「文件名#锚点或标题关键词」选读本技能的资料，文件名不带路径。省略章节只列目录。可一次指定多节，例如 `guide writing#动作 lighting#投影`。标题有重名时按目录细分。同节不重复返回，不读取词库。
- 改稿只查未核项，将新增的正文、人物栏、画风、质量和 UC 词合成一批。`batch --v5 --issues-only -` 只统计原库高频、直接命中且无歧义的普通词，保留专名、别名、低频、歧义、跨库、新增来源、原生词和缺项。`REVIEW` 仅列输入位置，例如 `L7x2` 表示第 7 行两处需人工核对。粘贴整稿时，行号按剥去说明与已预填预设后的待查文本计算。要看原句和普通词清单用 `--compact` 替代，单个词要详情用 `exact`。
- 含纯文本围栏时只取围栏内容，跳过故事、表格、色值、UC 说明和尺寸。标准标题下的已预填画风行、画师串、已有质量和负面底词也会跳过，新增项仍查。
- `exact` 每个带空格的词用引号。`batch -` 从标准输入读取 UTF-8 文本，也可读取用户提供的文件路径。支持单词列表或整段标签行，拆中英文逗号、去数字权重、角色前缀与尾逗号，忽略空行、注释、围栏和粗体标题，按标准拼法去重。`Character 1: standing, smile,` 或 `1.2::sunlight, shadow::,` 均可直接核词。带末尾句点的正式标签（如 `c.c.`、`kimi no na wa.`、`...`）会优先按正式词核验，不被当作短句或截断。
- 普通草稿完整核词，不根据个人预设删除子串。粘贴带分栏标题的成稿时，仅跳过明确的画师和画内文字栏、与预设整栏匹配的质量和负面，以及末部匹配的画风段。每个权重组写在一行内，相邻权重组之间用逗号或空格分隔。句末的独立小数可在闭合符前保留空格，避免被误当成新权重。关系短句推荐另起行并用句号收尾。混写时按中英文逗号区分标签与带句末标点的短句。例如 `1girl, solo, typo_tag, She sits by the window.` 中，前三项分别查词，末句标为 `REVIEW`。索引 `tags_index.sqlite3` 来自随包原始词库。索引缺失或比原始快照旧时回退检索原库，可运行 `py -3 scripts/build_index.py` 重新生成。自然语言里的逗号（如 `From the doorway, a beam reaches her hand.`）会优先整句归入 `REVIEW`。`REVIEW` 和画内原字 `TEXT` 走标准错误流。单用 `lookup.py exact` 或 `batch` 时默认缺词返回 1，`batch` 遇到纯短句、空输入或残缺权重返回 2。
- `search` 对空格或下划线分出的关键词做不限顺序的包含匹配，同一正式名或一个别名需要包含全部关键词。取正式名的 `copy=` 后半段，结果已有类别和频次时无需重复查询。例如查 `field depth` 可得到 `depth of field`。输出不要连带复制 `copy=`、类别或帖子数。
- 同一批内按规范拼法去重。跨轮仅复用当前对话里能确认的结果，不把提示词写成磁盘缓存。换库、改拼法、改变检索范围或语义时按需重查。短句里独立的属性也要核。冻结原串、格式指令和画内原字另按原文核对。
- `zh` 同查原中文表、原始快照、补充词表和所选范围内的 V5 用语，并保留实际分类（如 `grain` 在原库属画师类会排在通用词 `film_grain` 之后）。遇到同名角色先看所属作品。

<a id="draft"></a>
## 草稿中的可选行

在某个现有块的实物下方，可单独添加以 `@material ` 开头的材质行，用 `@detail ` 标记只在精细档保留的非材质细节。每个标记只管这一行（大小写不敏感）。其余普通行始终保留。示例为空间段中的一小组，基础灯与桌子不随开关消失。

```text
lamp, table,
@material A narrow highlight follows the brushed brass rim of the lamp.
@detail The pull chain hangs just above the table.
```

写作者决定实际内容。物体多时，先为关键物件写可选行。明确指定的材质写入普通行，不做删除候选。不要把整个块或尾行复述写成可选行。开关不会擅自改写用户已有的普通行，也不会猜出未提供的材质。合并查词只处理实际选中的行。另行比对全部候选时，可将含标记的可选行直接交 `batch`。交付不打印标记。

<a id="presets"></a>
## 个人预设与迁移

完整设置步骤见[个人预设和素材库](profile.md)。个人素材只在明确要求时通过 `lookup.py import-samples`、`find` 和 `show` 管理，操作示例见[收藏第一条素材](profile.md#samples)。

默认直接写稿。首次使用可选填质量词 `quality`、画风 `style`、画师串 `artist` 和通用负面 `uc`。只有用户明确要求保存时才写入，预设字段是提示词文本。管理参数与排版分开执行。

```powershell
py -3 -X utf8 scripts/finish.py --preset-status
```

想长期保存时，按需修改下例再执行。使用标准输入传 JSON，字符串内的换行写成 `\n`，反斜杠写成 `\\`。多行文本保留内部换行，首尾空白会去掉。

```powershell
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
'{"quality":"masterpiece, best quality,","style":"anime coloring,","uc":"lowres, bad quality,"}' | py -3 -X utf8 scripts/finish.py --save-presets -
```

- 仅更新传入键，空字符串或 `null` 清空该项。所有字段一起校验，成功后替换完整配置。`--skip-presets` 记住跳过，不清空已填内容。
- 文件位于 `~/.nai-v5-full/presets.json`。可用环境变量 `NAI_V5_CONFIG_DIR` 指定独立配置目录的绝对路径。读写失败时用 `--no-presets` 绕过配置，临时传各字段。普通排版不持久化输入。
- `--import-legacy "旧版的 assets 目录"` 仅导入非空项，旧文件不动。先保留旧目录，确认导入成功再自行归档。旧版有多个配置时逐个检查需要保留的内容。
- `--clear-presets` 重置当前预设及引导状态。覆盖或清空已有非空配置前会将原配置存入同目录的 `presets.backup.json`。`--restore-presets` 用该备份覆盖当前配置，备份仍保留。只有一份自动备份，重要配置另行保存。两份文件均为明文，不要提交或分享。需要彻底移除时也要处理备份。

<a id="finish"></a>
## 在对话内排版

从本技能目录执行。始终通过标准输入传入草稿，默认输出到当前对话，不创建临时草稿或下载链接。以下 PowerShell 用例可直接测试，先设置两段示例输入。用户已有的文件可直接传路径。画面需要的段数由内容决定。

```powershell
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$draft = "1girl, solo, smile,`n`n1.2::smile::,"
$duo = "2girls, earphones,`nCharacter 1: sitting,`nCharacter 2: standing,`n`n1.2::earphones::,"
$draft | py -3 -X utf8 scripts/finish.py --no-presets --body - --verify-tags --size-reason "为抬眼的方向留出余地"
$draft | py -3 -X utf8 scripts/finish.py --no-presets --body - --check-only
$draft | py -3 -X utf8 scripts/finish.py --no-presets --body - --strict-tags
$draft | py -3 -X utf8 scripts/finish.py --no-presets --body - --density simple --materials off --simple-quality
$draft | py -3 -X utf8 scripts/finish.py --no-presets --body - --density detailed --materials on --canvas 横+2 --lint
$duo | py -3 -X utf8 scripts/finish.py --no-presets --body - --backlit --canvas 横 --character "girl, black hair, yellow cardigan" --character "girl, brown hair, blue jacket"
$draft | py -3 -X utf8 scripts/finish.py --no-presets --body - --style "poster (medium), limited palette, halftone," --uc "lowres, halftone," --allow halftone --text "LAST POST"
$draft | py -3 -X utf8 scripts/finish.py --no-presets --body - --add-uc "hat" --add-uc "1.2::ribbon::"
```

- **叙述。** 常规先写故事和两张表，再贴排版结果。也可加 `--design`，输入第一行为下方结构的一行 JSON，第二行开始写草稿。标题是作品解说，不会传到画内。`idea` 与 `subtitle` 可省。没有准备说明时脚本只负责英文成稿、必要的 UC 变更和末句，助手仍需在完整新作前写说明。只要提示词则跳过解说。
- **正文。** 允许任意数量的非空画面段。默认尾行 1–4 个已在正文中出现的词或连续短语，权重 1.05–1.4。`--no-recap` 明确不设复述，`--free-form` 兼容无复述的旧稿。没有尾行时画风嵌到通用词末尾。`finish.py` 会将自然语言加权句末的句号移到闭合符外（如 `1.2::She looks away::.`），同时保留自带句点的正式标签（如 `1.2::c.c.::,`、`1.2::kimi no na wa.::,`）、数字结尾的保护空格，并将正文中的全角中文逗号自动统一为英文逗号。画内原字、预设画师串和锁定 UC 保持原样。局部替换可用 `--free-form --content-only`，只回传对应片段。对已排好的成品，先分离原画风，避免重复。
- **可选行。** `--density simple / standard / detailed` 表示精简、标准、精细。`--materials auto / on / off` 控制额外材质。自动时精简关、其余开。精细保留 `@detail`。这些开关只控制标过的行，没有标记时在构思和写词阶段按[物件开关](materials.md#switch)取舍。
- **人物和文字。** `--character` 与 `--text` 均可选且可重复。前者每次一个人的稳定身份和外观，后者每次一组画内原字。有栏位时，排版会核对越界编号、已识别的栏外角色和复述中颠倒的动作。提示保留在标准错误流或 JSON 的 `warnings` 内，不改动正文，不代替语义判断。`--no-people` 用于无人场景，不可与人物栏共用。
- [个人预设](#presets) 为空则省略。`--no-presets` 完全绕过个人配置，`--uc` 只替换本次通用负面。`--style`、`--artist`、`--quality` 分别覆盖本次对应栏位，`--no-style`、`--no-artist`、`--no-quality` 省略。`--simple-quality` 从质量词中移除 `ultra complexity` 和 `highly detailed`。
- **负面。** 正向完整 `backlighting` 标签或 `--backlit` 会自动从当前通用负面中仅移除 `backlighting`（若存在）。`--lock-uc` 冻结预填底版，也可紧跟文件路径。锁定不与任何 UC 改动混用。`--allow` 每次移除一个已存在的排除项，`--add-uc` 每次追加一项或一组已确认的专项词。`--medium` 与 `--content-only` 省略 UC，不能同时修改或锁定。只有实际改动才在末句前给一行说明。用户只要纯词时带 `--no-uc-note --no-size`。
- **全新未核稿**可加 `--verify-tags`。同一份输入先检查排版，再用 `batch --v5 --issues-only` 去重查一批，包含选中的正文、复述、人物栏、自定画风与质量、临时传入的 UC 和追加项。排除解说、画内字、已预填预设、画师串、冻结 UC 和未选行。查词诊断在标准错误流，标准输出只给成稿。默认遇到 `MISS` 会提示复核，保留原文并返回 0。仅有可识别的关系句时提示没有核到标签。实际错词要修正，已确认的库外候选和合理短句可沿用，勿把警告视为已命中。只有改动时才补核变化项。
- **严格核词**用 `--strict-tags`，它自带核词，也可与 `--verify-tags` 一起用。遇到 `MISS` 就返回 1 且不输出成稿。只有关系句而无可核标签时返回 2。两种模式下，`ALIAS`、`AMBIGUOUS`、`PHRASE` 与低频提示均按[来源](#sources)复核，不自行替换原词。格式错误、空输入、词库读取失败都中止排版。
- **已有核词结果**时只查余项，排版不加 `--verify-tags`。正常排版本身会校验。`--check-only` 仅在需要单独验证时使用，按原路径检查全部格式与冲突，成功不回传正文，警告或错误仍显示。`--lint` 只增加摘要（分别统计正文块数与复述项数），单独使用仍输出成稿。两者都不默认查词。`--size-only` 独立计算尺寸。
- **维护自检**可用 `py -3 tests/smoke.py --quick` 或 `py -3 tests/smoke.py --full`。省略参数执行完整测试。只使用临时配置，正常写稿无需运行。
- **复核**时注意正负同名、[媒介冲突](fields.md#uc)、角色、动作因果、光向、主体尺度和原意。短句、别名和歧义仍须判断。诊断不贴入成稿。

```json
{"idea":"她先在玻璃上给自己开了一扇窗。","title":"一口气的晴天","subtitle":"One Clear Breath","scene":["车窗蒙了一层雾。她用指腹擦出一个圆，刚好能看清窗外那棵树。","下一次呼吸会把这扇窗关上。"],"layout":[["圆心","清楚的树影"],["边缘","指尖沿着雾气留下一道弧"]],"palette":[["玻璃·雾青","#A9BCC0"],["树影·深松绿","#284840"]]}
```

<a id="json"></a>
## JSON 输入输出

`finish.py --spec -` 接受标准输入，`--spec 文件名` 读取 UTF-8 JSON 文件。`--body` 和 `--spec` 二选一。默认交付 Markdown，需要结构化结果才加 `--json-out`。例如把下面的对象作为 `--spec` 输入。

```json
{"body":"2girls, outdoors,\nCharacter 1: standing,\nCharacter 2: sitting,","characters":["girl, hakurei reimu,","girl, original, brown hair,"],"canvas":"横","no_recap":true,"no_presets":true}
```

- `body` 必填，`design` 可选。`characters`、`text`、`allow` 和 `add_uc` 可传一个字符串或字符串数组。排版开关用下划线，如 `strict_tags`、`no_style`、`no_artist`、`no_presets`。`style`、`artist`、`quality` 和 `uc` 仅本次覆盖。仅用布尔值 `lock_uc` 锁定已保存的负面。文件路径通过命令行传入。
- `flags` 可传画风裁剪项，如 `["no_years","no_light_particles"]`。也可用 `--no-3d`、`--no-render`、`--no-lineart`、`--no-years`、`--no-light-particles`、`--no-sharp-focus`、`--soft-face`、`--hidden-eyes`、`--no-blush` 处理已保存画风中的常见独立词。`--no-people` 另会去掉部分人物词。脚本不会理解或重写整段自然语言，需精确控制时直接传本次 `--style`。
- 可唯一核实的角色名仅在正文与复述中替换对应编号，不改变人物串顺序或画内原字。原创、重名及不确定者沿用栏号。
- 输出中的 `base_caption` 已含画风和复述。画师、质量词、画内字、人物栏和负面分别为 `artist`、`quality`、`text`、`char_captions`、`uc`。`scene` 是不带画风和复述的正文。还有尺寸、`design`、`warnings` 和 `tag_diagnostics`。排版输出可能含个人设置，分享前先检查。

<a id="canvas"></a>
## 尺寸只分方、横、竖

没指定或说方图就用 1024 × 1024。横版默认 1216 × 832，竖版对调。按画面需要调整长边，每格 64 像素，另一边在总面积 1,048,576 以内取最大的 64 倍数。例如横图需要铺开海岸时，`--canvas 横+2` 得到 1344 × 768。用户只说方向就足够，不追问。最后一句只给一组宽高和画面理由。

```text
py scripts/finish.py --size-only
py scripts/finish.py --size-only --canvas 横 --size-reason "给左侧的海湾多留一点空间"
py scripts/finish.py --size-only --canvas 竖+2
```

方法来源见 Miint-Sunny 的 [nai5-prompting](https://github.com/Miint-Sunny/nai5-prompting)、[署名及第三方声明](../NOTICE)和[许可](../LICENSE)。词库沿用各自来源。
