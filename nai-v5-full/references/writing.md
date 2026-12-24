# 把构图拆成可查的标签

先沿用画面方案和人物事实，缺项按[角色核对](library.md#identity)处理。按[自适应正文](house.md)列可见内容，已有核验结果直接复用。全新未核稿可在[排版时合并查词](library.md#finish)，否则只将未核项送[批量查库](library.md#lookup)。用 `--v5` 同查动漫主库、Launcher 补充库及 NAI 官方用语，先看词义和来源，再看 `cat` 与 `posts`。同义时优先可靠的常用正式词。`PHRASE` 仅供补句。只有 `launcher:autocomplete` 表明这个正式名有直接补全记录。遇到旧别名与新词冲突，按实际画面选。几十帖的冷门词和仅见于 e621 的画风词不作默认骨架。找不到合适强词就用通用标签加具体短句。专名按身份核对，默认提示词按[画面需要](fields.md#adapt)取舍。人物串以 NAI 原生 `girl` / `boy` 开头，不跟随 e621 别名改成 `female` / `male`。

## 优先查库用 Tag 与适合补短句的分界

| 需求 | 优先查库用 Tag | 适合补的英文短句 |
|---|---|---|
| 景别、角度、留白 | `upper body, from side, negative space` | `Subject on the right third.` |
| 持物、手势、支撑 | `holding pen, hand on table` | `Pen in right hand. Left fingertips pin the page.` |
| 表情和目光 | `smile, looking down` | `Eyes on the seal.` |
| 衣着和形变 | `white shirt, sleeves rolled up` | `Folds gather above both elbows.` |
| 前景遮挡、远处失焦 | `blurry foreground, railing, depth of field, blurry background` | `The rail clips the lower left corner.` |
| 入光、投影 | `sunlight, window, sunbeam, window shadow` | `Hard stripes fall across the desk to the right.` |
| 冷暖落点 | `sunset, reflection` | `Amber on her cheek. Cool fill below her chin.` |

**默认画法冲突时先删词。** 只戴一只手套时优先 `single glove`。如果通用标签容易诱发双侧展开或完整形态，就去掉冲突标签，保留兼容词并用一句话限定实际边界。

## 1 · 镜头与构图

按需看[横竖改版与特殊机位](composition.md#canvas)或[无人场景和尺度](composition.md#scale)。

- 先看必需部位。全身 `full body`，裁至大腿附近 `cowboy shot`，上身 `upper body`，近摄 `close-up`，风景优先 `wide shot` 或 `very wide shot`。近景只写入画部分。焦段感、占位、视觉引导见[构图](composition.md)。
- 主库可查 `from side`、`from behind`、`profile`。需要正面或四分之三视角时可取消主库过滤查 `front view`、`three-quarter view`。为合并库命中，不宣称已有客户端实测。高低用 `from above`、`from below`，画面倾斜用 `dutch angle`，近大远小的缩短用 `foreshortening`。视线与躯干朝向分开写。
- 鸟瞰用 `bird's eye view`，贴地仰拍可查 `worm's eye view`，两个正式名的 `eye` 前都没有连字符。普通俯拍和仰拍仍优先 `from above`、`from below`。`over shoulder` 是扛物，`over the shoulder` 在原库指回头。需要过肩镜头就用 `over the shoulder shot` 作短语，再指明哪一侧肩膀遮住什么。
- 构图候选有 `symmetry`、`negative space`、`perspective`。具体占比、左侧留白与裁切常要短句。站位按观众左右，手脚按人物自身左右。`looking at viewer` 只表达视线，需要时另交代躯干朝向。

## 2 · 动作与姿态

需要时从重心写到视线，近景略过镜头外的信息。多人先列共享交互，再逐人写专属动作。互斥的姿态、表情和视线用明确主语。优先用已核角色名，原创、重名或不确定的角色沿用 `Character 1:` 等原栏号。交接检查[接触阶段](fields.md#contact)，衣料、滞后与受力见[材质和动作](materials.md)。按需选[动作瞬间](action.md#beat)、[双人交锋](action.md#pair)或[装束与战损](action.md#gear)。

例如 `standing, giving, envelope,` 表达共同场景。其后用 `Character 1: leaning forward, smile, looking at another,` 和 `Character 2: head down, closed mouth, looking down,` 分清归属。再点明哪只手递出、哪只手接住，尾行不要把个人动作重新变成共享标签。

| 先后 | 查词方向 | 关系检查 |
|---|---|---|
| 主姿态 | `standing`、`sitting`、`kneeling`、`lying`、`on back`、`on side` | 坐在哪里，膝盖、地面或椅面如何承重 |
| 躯干与头 | `leaning forward`、`leaning back`、`arched back`、`twisted torso`、`head tilt` | 分清胸口朝向、转头和眼睛看的方向 |
| 手势和支撑 | `holding envelope`、`holding strap`、`reaching`、`hand on own knee`、`arm support` | 左右手各碰哪一个面，能否够到，谁托住重量 |
| 腿脚 | `legs together`、`crossed ankles`、`crossed legs`、`contrapposto` | 屈膝角度、落脚点和承重腿用短句补足 |
| 神情 | `smile`、`closed mouth`、`one eye closed` | 闭眼时去掉矛盾视线和共享瞳孔高光 |
| 视线 | `looking at another`、`looking at viewer`、`looking down`、`looking up`、`looking to the side` | 有目标再点出注视哪个部位或物件 |

单人未分栏的版权角色优先把名字与作品紧跟人数放镜头段，原作常服只补确定的辨识点与必要变化。原创角色与换装先查发眼、衣物层次、材料和状态，如 `open jacket`、`sleeves rolled up`、`leather gloves`、`silk`、`satin`、`shiny clothes`、`floating scarf`。补句点明衣料受力位置。稳定特征按[分栏规则](fields.md)放置。

## 3 · 远中近景与虚实

需要纵深时可按近、中、远安排实际看得见的层次，不印层名。不涉及景深时可合写或略去。`foreground`、`midground`、`background` 是分析用语，在当前离线快照中没有单独命中。查具体物件和效果，再补方位。

- **近。** 查 `maple leaf`、`potted plant`、`railing` 等实际物体。仅在失焦时用 `blurry foreground`，边缘清晰时写明位置和清晰范围。避免挡住关键触点。
- **中。** 核 `wooden chair`、`desk`、`wooden floor`、`stone stairs` 等支撑位置。具体对焦对象用短句，例如 `Both faces and the letter in focus.` 有前后距离时按要求指定谁清楚。主体没有道具时只交代位置和焦点。
- **远。** 查 `library`、`bookshelf`、`train station`、`railroad tracks`、`cityscape` 等地点和结构，再选 `depth of field`、`blurry background`。有离焦光点才加 `bokeh`。若要求远景清晰，用短句写出层次和纵深。

## 4 · 光效与阴影

延续构思中的光、视觉重心、明暗面积和颜色。画风按构图取舍，嵌于通用词末部，若有复述则紧靠其上。

实际照明归通用词，可在尾行回扣关键光效。先定来光方向、受光面、遮光物与受影面，再补环境反光。按需选[光影示例](lighting.md)、[明暗布局](lighting.md#values)、[冷暖分区](lighting.md#mixed)、[雨窗](optics.md#pane)、[倒影](optics.md#reflection)或[折射与透光](optics.md#light)。

| 查词层 | 核过的候选 | 需要落实的事 |
|---|---|---|
| 时段天气 | `morning`、`sunset`、`night`、`fog` | 天空亮度、地面反光或雾的远近影响 |
| 光源与方向 | `sunlight`、`moonlight`、`lamp`、`sidelighting`、`backlighting` | 左右、前后、高低，光先碰到谁。逆光切相应 UC |
| 光效 | `sunbeam`、`light rays`、`lens flare`、`dappled sunlight`、`reflection` | 哪条边亮、光束穿过什么、什么材质反光。按需选词 |
| 投影与反差 | `shadow`、`window shadow`、`shaded face`、`high contrast` | 遮光物、受影面、方向和边缘软硬。脸部暗面与物体投影分开写 |
| 冷暖 | `sunset`、`moonlight` 等有依据的来源 | 说明光色在哪个面，避免堆叠互斥的时段和颜色 |

例如窗外斜光先核 `sunlight, sunbeam, window shadow,`，再补 `A narrow stripe crosses the knuckles from the left.`。实际焦点写空间段，光源与投影写光影段。预设画风自带的粒子与锐度按[预设取舍](fields.md#adapt)单独调整。
