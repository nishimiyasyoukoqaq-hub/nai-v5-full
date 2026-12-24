"""Opt-in local prompt references. No sample data in the installation directory."""
import json
from pathlib import Path
import re
import sys

import presets

KEYS = {"id", "title", "base", "tags", "characters", "note", "curated", "group",
        "quality", "style", "uc", "text", "image"}
ARRAYS = {"tags", "characters", "text"}


def validate(rows):
    if not isinstance(rows, list):
        raise ValueError("素材库需要 JSON 数组")
    seen = set()
    for pos, row in enumerate(rows, 1):
        if not isinstance(row, dict) or set(row) - KEYS:
            raise ValueError(f"第 {pos} 条有未知字段或并非对象，请核对字段名")
        for field, value in row.items():
            if field == "curated":
                valid = type(value) is bool
            elif field in ARRAYS:
                valid = isinstance(value, list) and all(
                    isinstance(v, str) and v.strip() and "\x00" not in v for v in value)
            else:
                valid = isinstance(value, str) and "\x00" not in value
            if not valid:
                raise ValueError(f"第 {pos} 条的 {field} 类型或内容有误")
        key = row.get("id", "")
        if not re.fullmatch(r"[\w-]{1,64}", key) or not row.get("base", "").strip():
            raise ValueError(f"第 {pos} 条需要有效 id 和非空 base")
        if key.casefold() in seen:
            raise ValueError(f"第 {pos} 条编号重复")
        seen.add(key.casefold())
        image = row.get("image", "")
        if image and not re.fullmatch(r"[\w .-]+\.(?:png|jpe?g|webp)", image, re.I):
            raise ValueError("image 只填本地图片文件名，不填路径或网址")
    return rows


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("素材含重复的 JSON 字段")
        result[k] = v
    return result


def load():
    path = presets.directory() / "samples.json"
    try:
        data = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return []
    return validate(json.loads(data, object_pairs_hook=unique))


def add(args):
    path = args.source
    raw = (sys.stdin.buffer.read().decode("utf-8-sig") if path == "-"
           else Path(path).read_text(encoding="utf-8-sig"))
    if args.id is not None:
        rows = [{"id": args.id, "base": raw.strip(), "title": args.title or ""}]
    else:
        if args.title is not None:
            raise ValueError("--title 仅配合 --id 导入纯文本")
        try:
            data = json.loads(raw, object_pairs_hook=unique)
        except json.JSONDecodeError:
            rows = [json.loads(line, object_pairs_hook=unique) for line in raw.splitlines() if line.strip()]
        else:
            rows = data if isinstance(data, list) else [data]
    if not validate(rows):
        raise ValueError("没有可导入的素材")
    root = presets.directory()
    with presets._writer(root):
        old = load()
        pooled = {r["id"].casefold(): r for r in old}
        for row in rows:
            key = row["id"].casefold()
            if key in pooled and not args.replace:
                raise ValueError("素材编号已存在。换一个 id，或确认整条替换后加 --replace")
            pooled[key] = row
        updated = list(pooled.values())
        if updated != old:
            if old:
                presets._atomic(root / "samples.backup.json", old)
            presets._atomic(root / "samples.json", updated)
    print(f"已处理 {len(rows)} 条，个人素材库共 {len(updated)} 条。")
    return 0


def find(args):
    terms = [t.casefold() for t in args.terms]
    matches = []
    for row in load():
        if args.group and row.get("group", "").casefold() != args.group.casefold():
            continue
        if args.curated and not row.get("curated"):
            continue
        pool = "\n".join([row["id"], row.get("title", ""), row["base"], row.get("note", ""),
                          *row.get("tags", []), *row.get("characters", [])]).casefold()
        if all(t in pool for t in terms):
            matches.append(row)
    matches.sort(key=lambda r: not r.get("curated"))
    for row in matches[:args.n]:
        preview = row.get("title") or " ".join(row["base"].split())[:80]
        print(row["id"], "★" if row.get("curated") else "-", preview)
    if not matches:
        print("个人素材库为空或无匹配。可用 import-samples 添加素材。", file=sys.stderr)
        return 1
    return 0


def show(args):
    if args.base_only and (args.with_uc or args.with_style or args.with_text):
        raise ValueError("--base-only 不可与额外字段合用")
    data = {row["id"].casefold(): row for row in load()}
    ids = list(dict.fromkeys(k.casefold() for k in args.terms))
    if any(key not in data for key in ids):
        print("找不到指定素材，请用 find 核对编号。", file=sys.stderr)
        return 1
    for key in ids:
        row = data[key]
        if args.base_only:
            print(row["base"])
            continue
        print("[" + row["id"] + "]", row.get("title", ""))
        print(row["base"])
        for i, char in enumerate(row.get("characters", []), 1):
            print(f"Character {i}", char)
        if row.get("note"):
            print("笔记", row["note"])
        if row.get("image"):
            print("参考图片文件名", row["image"])
        if args.with_style:
            for field in ("style", "quality"):
                if row.get(field):
                    print(field, row[field])
        if args.with_uc and row.get("uc"):
            print("UC", row["uc"])
        if args.with_text and row.get("text"):
            print("画内文字", *row["text"], sep="\n")
    return 0
