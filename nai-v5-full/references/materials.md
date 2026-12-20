# 材质、接触与动作惯性

<a id="switch"></a>
## 物件材质开关

优先听用户当次指令，在落笔时生效。用户说“简单点，材质交给模型”就关。明确要求只给某个物件加材质时限定到该物件。只说“开”或“关”且正在续改，沿用到本组结束。新主题默认自动。

| 模式 | 写哪些物件 | 同一盏灯在同一张桌上 |
|---|---|---|
| 关 `off` | 省略额外材料、纹理和表面特写，保留物件、动作、指定材质和必要光向 | `lamp, table,` |
| 自动 `auto` | 简单图按关。标准稿补焦点或手里物件，其他交给模型。复杂图再考虑前景遮挡物、家具和建筑 | `lamp, wooden table,` |
| 开 `on` | 逐一检查可辨认的关键实物。给每件值得说明的物体选一个主材质或表面特征。成排同类物件合写 | `lamp, wooden table,` 后补 `One narrow highlight follows the brushed brass rim of the lamp.` |

先判断是否看得出材料。金属、玻璃、石材、木料、纸张与陶器按形状、反光、透光和接触选择一两项证据。没有明确资料时只写可见效果。远处的小船不必写木纹，雾中窗户不必写玻璃厚度。用户点名的玻璃杯即使关闭仍保留 `drinking glass`。

手持物跟动作或造型变化，环境物件跟空间关系，投影和反光位置写进光影。稳定服装随人物身份放置。把材质紧跟在对应物件后，多个物件用短句指定归属，避免一个光泽词影响整张图。画风只嵌入一次，有复述就紧贴其上方。

脚本需要可切换草稿时，把额外材质整行标为 `@material`，精细档才要的非材质细节整行标为 `@detail`。每行只用一个标记，单独放在对应物件下方。基础物件与指定材质始终写在普通行中，去掉可选项后相邻内容可以合段。见[脚本示范](library.md#draft)。

## 同一束光下区分材料

下表标签已按随包 Danbooru 分区核对。先选真实物件，再用短句把视觉特征限定在对应部位。无需把一件衣物的所有材质都列出来。

| 目标 | 先查的标签 | 画面里的可见证据 |
|---|---|---|
| 柔软丝料或缎面 | `silk`、`satin`、`shiny clothes` | `A broad highlight narrows where the sash twists at the knot.` 按目标选材，别把整套衣服一起提亮。 |
| 蕾丝和褶边 | `lace trim`、`frills`、`wide sleeves` | `The scalloped cuff overlaps the glove. The inner folds stay dark.` 只装饰边缘时指定袖口。 |
| 薄纱 | `see-through sleeves` | `The outline of the dark inner sleeve softens behind the outer layer.` 写清内层与外层，透明范围止于袖口。 |
| 厚外套 | `coat`、`long sleeves` | `Two deep folds stack above the bent elbow. The heavy hem hangs straight.` 让重量影响下垂和转折。 |
| 皮革 | `leather gloves` | `Small creases gather at the knuckles. The palm stays taut against the handle.` 把褶纹集中在关节。 |
| 金属配件 | `armor`、`gold trim`、`reflection` | `A narrow bright stripe follows the brass rim. The dark floor reflects along its lower edge.` 指明金属在哪，避免皮肤一起发亮。 |
| 玻璃 | `drinking glass`、`water`、`reflection` | `The table edge shifts where it passes behind the water. Two highlights trace the rim.` 杯后线条的偏移比笼统写亮更明确。 |
| 水晶和宝石 | `crystal`、`gem`、`jewelry` | `One facet catches the window. The adjacent facet reflects the dark sleeve.` 控制亮面的数量和朝向。 |
| 潮湿衣物 | `wet clothes`、`water drop` | `Only the lower hem is damp. Drops hang from the lowest fold.` 先界定湿区，避免误把整身画湿。 |
| 水花 | `splashing`、`ripples` | `A fan of drops rises from her fingertips. Rings spread from the same point.` 飞溅的起点和水纹的中心要对得上。 |

## 一帧里的动作顺序

1. **承重。** 先找接触面。坐下时座面托住身体，手掌支撑会压住布料。站姿可用 `contrapposto`，补清承重脚和另一侧放松的膝盖。
2. **牵拉。** 找固定点、施力点和松弛区。手扣住肩带时，带子在肩和手之间拉直，包体下方仍有重力。`The strap pulls taut between shoulder and fist. The bag swings behind her hip.`
3. **滞后。** 转身时躯干、头发、衣摆不必同时完成转向。`twisted torso, floating hair,` 后补 `Her shoulders turn left. The hair ends still trail to the right.` 动作结束时可让围巾越过已经停下的肩。
4. **风向。** `wind, floating scarf,` 后补 `The loose end streams right while the knot stays against the collar.` 区分风推和身体带动。没有风也可以有惯性，不必额外加风和飘落物。
5. **遮挡与余量。** 双手交接时确定在镜头前的手、露出的物件边缘和指尖受力处。回看手腕是否连得上前臂。近景只写可见的一段，避免补出第三只手。

## 改稿时先定位一处

- **像塑料。** 比较衣料、皮肤和配件的亮斑形状。如果三者一样，保留金属窄反光，改衣料高光宽度，减掉不适用的全局渲染。不要把所有反光一起压掉。
- **动作僵硬。** 先检查支撑面和肩胯方向，再给轻薄末端一个延迟方向。一个姿态只表现一个阶段，别把起步、腾空和落地同时写进一张图。
- **前后穿插。** 逐一标明谁在前、谁遮住哪段边。用[双人触点](fields.md#contact)检查物体数量，需要大面积曲面受光看[打光](lighting.md)。
