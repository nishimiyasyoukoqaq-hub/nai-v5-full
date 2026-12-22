# 光源、阴影与环境光色

按照构思里选定的光安排具体落点。平面、剪影和有意反常的光保留其设定。先决定最值得被照亮的部位、需要保留的暗部和光源位置，再确定遮光物、受影面与补光来源。下表标签已按随包 Danbooru 分区核对，只选画面需要的方案。

## 从构思选光

- 想表现寂静时，可以让一小块窗光落在停下来的笔尖，书架保持低反差。想表现开阔感时，尝试大面积漫射天光，让远岸保留轮廓。想表现体积时，用侧光分开褶峰和褶谷。先对比明暗分布，不必固定使用金色傍晚。
- 主光通常一个方向。多个实际光源要分别说清范围、颜色和主次。真实物件先确定材质再写反射。暗处若要看清五官，给一处有来源的补光。若本来就是剪影，保留暗面。
- 交付前从光源走到受光物，再顺投影找到承接面。核对视角变化后哪一侧可见，影子会不会越过桌沿，手遮住纸时光斑是否跟着截断，水面反射是否只影响临水物体。颜色从主光与环境选，避免同一面无因变色。
- 以观者方向描述画幅，以人物自身描述左右手与脸。方向冲突先修正文或机位，不要补一组相反标签来抵消。

## 根据可见结果选择光线

| 画面目标 | 可选标签 | 补充光落在哪里 |
|---|---|---|
| 正面柔光，脸部保留体积 | `window, sunlight, shadow` | `A broad window ahead on the left lights both eyes. A soft shadow falls beneath the jaw.` |
| 半张脸切光 | `sidelighting, high contrast, shadow` | `Light reaches her left cheek only. A straight shadow edge crosses the bridge of her nose. Cool fill on the right.` |
| 背后低日与轮廓光 | `sunset, backlighting, reflection` | `A thin gold edge follows the far shoulder. Light off the water lifts the shadow under her chin.` |
| 顶光与桌面反射 | `overlighting, lamp, shaded face, reflection` | `A lamp directly above lights the crown. The white desk sends a little light back under the brows.` |
| 百叶窗或窗格 | `sunlight, window blinds, window shadow` | `Narrow stripes cross the wrist and bend over the sleeve onto the desk.` |
| 树荫中的斑光 | `dappled sunlight, shadow` | `Small gaps in the canopy light the knuckles. The eyes stay in shade.` |
| 水面反射和焦散 | `reflection, caustics, ripples` | `Broken bands of light curve along the underside of her forearm beside the pool.` |
| 夜间冷暖对照 | `night, moonlight, lamp` | `Cool light outlines the right sleeve. The lamp on the left warms the fingers and page.` |
| 发丝透光 | `sunlight, backlighting` | `Fine strands glow amber along the outer edge. Dense hair stays dark at the roots.` |
| 雾中可见的光束 | `fog, sunbeam` 或 `fog, light rays` | `One shaft passes through the arch and ends on the boat. The far bank stays dim.` |

不要把表格当成一整串。轮廓光可以来自侧后方，但只有确实逆光才切逆光 UC。普通侧光用 `sidelighting` 加落点。半脸切光先找遮挡边缘，例如窗框或半扇门。方位用补句区别，例如 `Light falls on her left cheek.` 指人物左脸，`Sunlight enters from frame left.` 指画幅左侧。完全藏脸的画面不引用五官示范。

## 明暗分区与投影

- **高调留白。** 先留一块明亮背景，保留头发和衣物的深色轮廓。明确亮到失去边界的是哪一段，例如 `The far bank fades into ivory haze. Her dark sleeve stays distinct.`
- **低调暗场。** 把亮点分给主动作与一个次要反光。暗处仍保留相邻物体的色差。脸需要可读时先加一处有来源的反射光，别把整个背景一起提亮。
- **投影。** 写清遮光物和承接面。光从画面左上来，杯影沿桌面往右下，接触处最深。大光源通常产生较软的阴影边界，窄直射光适合清楚的窗框边缘。不要让同一只手在同一平面留下互相矛盾的阴影。
- **颜色。** 先定主光和环境各落在哪一面。全画面偏蓝时先检查天空、水面和后期是否都在加冷色，保留需要的蓝衣和蓝眼。用 `Peach light on the fingertips. Cool grey in the cuff folds.` 这样的局部关系限定颜色。

## 新收录的光线词怎样选

- 随包补充库收录有 `overlighting`（顶光）、`horizontal spotlight`（横向聚光灯）和 `phone light`（手机屏幕光）的直接补全记录。按实际光源选。手机在脸下方时，可补 `The screen lights her chin from below.`。明亮背景 `bright background` 可以没有逆光，别按旧别名自动切换逆光 UC。
- `rembrandt lighting` 虽有补全记录，仅 3 帖。需要脸颊上的三角亮区时，优先 `sidelighting, shadow`，再写 `A small triangle of light remains on the far cheek.`。
- `rim light` 和 `rim lighting` 在 `--v5` 中列为常用短语。按实际光位选 `backlighting` 或 `sidelighting`，如果只要一小段亮边，具体说明在哪一侧发梢或衣缘。

## 面部阴影与腮红

1. 先看脸在画幅里有多大。全身、远景或强明暗画面，如预填画风里带有眼睛、腮红或高光强化，可按需用 `--style` 降低对应权重。数值只作调试起点。
2. 轻微气色可选 `light blush`，需要明显情绪才用 `blush`。只想给脸颊加暖色，去掉不需要的 `nose blush`，用 `A soft peach tint stays low on both cheeks.`。腮红留在人物润饰或对应人物的表情，灯光颜色仍写光影段。
3. 半脸阴影被抹平时，先去掉均匀照亮整张脸的补句，减弱全局皮肤提亮。两人受光不同，就给每个人分别写受光边界。只有一人睁眼时避免全局强化瞳孔。
4. 审查[通用 UC](fields.md#uc)是否直接排除本次目标。需要逆光时如 UC 中含 `backlighting` 只移除它，不要顺手撤掉其他负面项。若预设画风带光尘而本次需要洁净空气，按需通过 `--style` 去掉粒子词。保持同一构图，每轮只改一个有疑问的光照关系。

<a id="values"></a>
## 让明暗面积和焦点各有位置

沿用已定调子，把亮、灰、暗落实到可见的面。构思用的大致面积无需写成百分比。决定视线次序的是局部反差和边缘，一小段暗线也能成为亮画面的焦点。

- 暗调车站可用 `train station, night, sidelighting, envelope,` 补 `The roof and platform merge into one dark mass. A sliver of light catches the envelope against her black cuff.` 让灯光止在信封，别让整幅一起提亮。
- 明亮雾景可用 `fog, bridge, railing,` 补 `The pale bridge fades into fog. The nearest rail remains a thin dark stroke.` 阴天也能成立，不额外要求逆光。
- 想保住层层纵深，可让最暗的柱子框住一段有细节的中灰走廊，最远的出口最亮。若两个人物有意呼应，允许两处反差相近。平涂、单色或微弱反差都可保留。

<a id="mixed"></a>
## 冷暖分区与多光源

先认清两束光各照到哪个面。要一主一辅，就用覆盖范围区分。要双色分离，用背光面或衣褶本色隔开。要柔和过渡，让两色在同一受光面相遇。不要把这三种安排同时套上。

例如 `lamp, moonlight, window, sidelighting,` 后接 `Lamplight warms the page and the palm resting on it. Cool light from the right window grazes the outer cuff. The fold between them stays dark.` 按场景选实有光源。若副光处于身后并实际勾边，再定是否需要逆光。暗部有环境反射时保留淡色，勿一概压黑。

同一房间的两人可各受不同的光。换镜头时保留灯与人的真实位置，改画面方位。水波、玻璃和薄羽改变光路时，见[介质与透光](optics.md#light)。
