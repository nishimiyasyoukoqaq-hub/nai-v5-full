# 第三方来源与许可

适用于 NAI V5 Full 提示词双技能 v1.2.0，整理于 2026-12-24。发行包将以下资料与技能文档、脚本一同提供。第三方许可按各自适用范围保留。程序许可证不代替平台条款、角色及商标权利，也不表示来源方参与或认可本版。

## 技能与视觉方法

- [Miint-Sunny / nai5-prompting](https://github.com/Miint-Sunny/nai5-prompting) 提供 NovelAI V5 构思与写法的上游方法。本包基于既有本地改编继续整理。修改记录与原声明见 [NOTICE](NOTICE)，许可全文见 [LICENSE](LICENSE)。
- [Elowwwen / Fanfic-background-assistant](https://github.com/Elowwwen/Fanfic-background-assistant) 的背景核对方法经上游引入，所附 MIT 声明保留在 [NOTICE](NOTICE)。
- 本项目的摄影经验参考自 B 站 UP 主 [LINXIAO临砸](https://space.bilibili.com/305245513)（UID 305245513）。 感谢分享。此处仅标注经验来源，不表示该作者参与维护或为本项目背书。
- 构思参考吸收了提供给本项目的本地手册中的通用摄影与分镜思路。涉及 `krea2-photographic-director`、`editorial-pose-camera`、`storyboard-composition-director` 和 `salmon-knight-krea2`。本包以自写说明与例子介绍机位、造型、明暗和形态等方法，不随包附带这些手册、原图、模型或第三方工作流。未核实这些本地手册的作者或原始发布地址，未将它们标为官方资料或另行授予许可。
- `v5_terms.tsv` 的文档词参考 [NovelAI 标签说明](https://docs.novelai.net/en/image/tags/)。构图和光影短语独立标记为用法示例。

## 12 月 22 日新增参考

本版新增的美术设计方法来自 B 站 UP 主陆玹玙，已征得本人同意。参考项目为 [Luxvanyu / prompt-craft](https://github.com/Luxvanyu/prompt-craft)（提交 `721aaed`）。本版重新编写了明暗布局、混合光源、介质、动作、机位和系列设计等说明。未打包该项目的语料和程序。其 MIT 许可声明附于文末。

漫画分镜的读序、场景延续及局部出场分栏参考 Miint-Sunny 的 `nai5-comic-storyboard` 和 `nai5-comic-writing`，按本版的可选预设与交付顺序改写。上游出处和 GPL-3.0-only 声明见 [NOTICE](NOTICE)。

## 离线词库

- `tags.tsv.gz` 包含 Danbooru 和 e621 的合并快照。分区与格式参见 [DraconicDragon / dbr-e621-lists-archive](https://github.com/DraconicDragon/dbr-e621-lists-archive) 及[分类表](https://github.com/DraconicDragon/dbr-e621-lists-archive/blob/main/tag-lists/danbooru_e621_merged/README.MD)。本地沿用已有快照，原始生成日期未核实。下附该归档项目的 Unlicense 原文。数据源为 [Danbooru](https://danbooru.donmai.us/) 与 [e621](https://e621.net/)。
- `launcher.sqlite3` 中的中英对照取自 [ffdkj 中英标签表](https://github.com/ffdkj/ffdkj-Danbooru_Tag-Chinese-English-Translation-Table/tree/66914d8daecf87e7714b5c40a81441fd0bec7e8f)。本版沿用此前公开版从与 MIT 许可同一提交的 `tag.sqlite` 导入的 343,365 条译名记录。提交号 `66914d8daecf87e7714b5c40a81441fd0bec7e8f`，输入文件 SHA-256 为 `c93071dbbd00664efff2ffaf7b7711ec133b8df1043937ef0e1059097f034461`。在本地规范化英文名称大小写和译文空白，再按名称合并。
- 同库的直接补全与关联字段来自 [NAI Launcher](https://github.com/Aaalice233/Aaalice_NAI_Launcher) 中既有的 Danbooru 标签候选，分别有 74,084 和 9,825 个名称，两类有重叠。保留名称、类别与当时帖数，未打包搜索原文、时间戳、账号、缓存原文件、程序或凭据。下附 Launcher 的 MIT 声明以便追溯软件来源，不据此主张第三方平台数据许可。
- `zh.tsv` 是已有的中文辅助索引。`tags_index.sqlite3` 由随包 `tags.tsv.gz` 通过 `scripts/build_index.py` 构建。特殊名称与标点由本地索引和补充库辅助判断。

## ffdkj 中英标签表

```text
MIT License

Copyright (c) 2026 ffdkj <2624696826@qq.com>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## NAI Launcher

```text
MIT License

Copyright (c) 2026 NAI Launcher Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## dbr-e621-lists-archive

```text
This is free and unencumbered software released into the public domain.

Anyone is free to copy, modify, publish, use, compile, sell, or
distribute this software, either in source code form or as a compiled
binary, for any purpose, commercial or non-commercial, and by any
means.

In jurisdictions that recognize copyright laws, the author or authors
of this software dedicate any and all copyright interest in the
software to the public domain. We make this dedication for the benefit
of the public at large and to the detriment of our heirs and
successors. We intend this dedication to be an overt act of
relinquishment in perpetuity of all present and future rights to this
software under copyright law.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
IN NO EVENT SHALL THE AUTHORS BE LIABLE FOR ANY CLAIM, DAMAGES OR
OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
OTHER DEALINGS IN THE SOFTWARE.

For more information, please refer to <https://unlicense.org>
```

## prompt-craft

```text
MIT License

Copyright (c) 2026 Luxvanyu

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
