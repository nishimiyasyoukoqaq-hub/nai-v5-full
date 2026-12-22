# 漫画转写

<a id="layout"></a>
## 生成范围

用户定稿优先。新故事先用[漫画导演](../../visual-concept/references/storyboard.md)，缺同级技能就先定读序、每格变化与连续状态。默认同轮完成，只有明确要求先看分镜才停。只改一格只给替换内容，说明牵动的前后状态。普通漫画风单幅不启用以下规则。

- 要一张多格图时按页生成。仅说四格默认一页 2×2，从左到右、从上到下。逐页可独立复制，字段不写「同上」。分组生成只写当组布局。
- 逐张生成时每张按普通单幅完整写，复写入镜的外观、持物和光向。不要带入整页格数、其他格动作、边框或位置词。无既定生成方式的长条漫可建议按屏分组，保留读序和接缝。别擅自删格。跨页换装、反打和场景延续见[连续性](#continuity)。
- 正面开头按本次画面可辨身份去重写人数，再写版式、读向与共同环境。每格用位置和大小唯一定位，如 the narrow top left panel，不用编号代替位置。按读序逐段写新增信息。破框写所属格、越界部位、方向和遮挡范围。叠影注明时刻，不增加底格或身份。

<a id="slots"></a>
## 选择人物栏

1. 简单整页先用通用词按格拆段。需要分人时按原规则每人一栏，稳定造型进栏，互斥动作在对应格逐人归属。不同格的状态不要堆在公共段。
2. 同人跨格动作容易串位、局部特写多或用户指定按出场定位时，可整页改用按出场拆框。此时覆盖普通人物栏规则。通用词负责共同条件和格位，每个栏用同一套位置短句绑定这次出场，包含可见外貌、服装、动作与持物。脸部特写不写鞋，手部特写不写脸。两人同格可分两栏，局部互动也可合写。框数不等于人数或格数。别再叠一套身份栏。
3. 拆框时在成稿外附「人物串编号 | 格位 | 格内位置」。若界面支持，提示从 AI’s Choice 切为 Custom，在 Character Positions 按整页相对位置摆放。位置只作引导，不能保证锁格。框数不足时优先把简单局部放回对应正面段。保留指定布局，逐张生成仅作备选。

<a id="continuity"></a>
## 多页里的固定特征、变体与空间

只沿用当前故事需要的事实，内部区分人、阶段和场景，不向用户额外交表。换装不会新增身份，闪回按所处时间取状态。沿用用户锁定的字符串，另有冲突要指出。

- **人和状态**。例如同一个人固定短棕发，出门穿制服，后来套雨衣，进门后把雨衣挂起来。制服在雨衣里只露领口，就只写外层与露出的领口。雨衣挂好后移到空间段，人物栏恢复制服。闭眼、裁切、手里拿的东西随本格。逐页独立生成要写清本页可见事实。
- **空间**。反打只交换画面位置，窗与桌、门与灯的关系仍在。前一页杯子被挪到窗台，本页从另一侧拍就补 `The cup remains on the sill beside the curtain.` 杯子出画不写，之后入镜仍在窗台。日光来源跟窗走，换时间才另定照明。
- **单页多状态**。同人雨前雨后并列时，把互斥衣物放回相应画格或[出场栏](#slots)。要用直格缝时，可写 `Even white gutters separate the four panels.` 有意破框时只限定越过的边和覆盖范围，避免整页再要求完整边线。

<a id="output"></a>
## 成稿与检查

完整新漫画以逐格表替代单幅故事和构图表，配色全页共享。只要词省略解说。其余按[通用交付顺序](house.md#presentation)。已有画风时仅内嵌一次。画师串、质量词与负面只用用户预填或指定的内容。用 `finish.py` 逐页排版，人物栏逐个传 `--character`。成稿外的定位建议放在最后一句尺寸之前。

- 对白先在对应格说明气泡位置、尾部朝向和说话人，旁白框与声效分开。按读序用 --text 逐条传原文，不把格号、说话人标签印进画面。静默格不加字，整页无字才用 silent comic。检查全局排字开关与 UC 是否压制文字。
- 未提供负面时省略负面栏和移除参数。已提供时，仅在需要分格和同人重复出场、且底版包含对应排除项的情况下使用 `--allow frame` 或 `--allow "multiple views"`。网点需求另核 `halftone`。锁定负面时只提示冲突。普通单幅不自动移除。
- 从最终各栏反读。漏格先看位置是否唯一、是否有全局动作串格。人物漂移检查局部可见身份和左右手。对白错位先核气泡尾与顺序。文字校验不能代替实图验证。

<a id="example"></a>
## 四格拆框示例

《没寄出的信》整页草稿。下列五块依次为标准输入和四个 `--character` 值。可用 `finish.py --body - --no-presets` 搭配这四个参数，零配置时无需传 `--allow`。四框分别落在左上偏左、右上中央、左下中央、右下偏左。

```text
1girl, solo, comic, 4koma, silent comic, table,
Four bordered panels form a two by two grid. Read left to right across each row.
The same table runs through all four panels.

1.2::4koma::, 1.1::silent comic::,
```

```text
girl, short hair, brown hair, upper body, profile, envelope,
In the top left panel she holds a sealed envelope in her right hand and looks right.
```

```text
close-up, envelope, outstretched arm,
In the top right panel her right hand offers the envelope to the right. Its upper corner bends.
```

```text
close-up, envelope,
In the bottom left panel her fingers tighten and draw the envelope back to the left. The corner stays bent.
```

```text
girl, short hair, brown hair, wide shot, open book, chair, envelope,
In the bottom right panel she slips the bent corner between the pages with her right hand. The chair opposite her is empty.
```
