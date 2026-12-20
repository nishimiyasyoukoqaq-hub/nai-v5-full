"""Assemble a NEW prompt from a scene body and user presets, writing Markdown to stdout."""
import argparse
import difflib
import json
import re
import sqlite3
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

sys.dont_write_bytecode = True
import presets
from prompt_syntax import WEIGHT, WEIGHT_END, check_weights, filter_items, ungroup, is_literal

# Reserve rendering, medium, post-processing and quality only. Scene lights,
# optical effects, depth of field and physical shadows belong in the body.
DEDICATED = re.compile(
    r"(?i)(?:masterpiece|best quality|very aesthetic|amazing quality|"
    r"(?:ultra|high) complexity|highly detailed|path tracing|clean lineart|"
    r"highres|absurdres|cel shading|semi-realistic|3d background|watercolor|"
    r"watercolor \(medium\)|film grain|soft painterly shading|thin lineart|colored lineart|halftone|"
    r"soft shading|painterly|retro artstyle|graphic design|anime style|ink wash painting|poster \(medium\))"
)

def is_known_dot_tag(value):
    return value.rstrip().endswith(".") and is_literal(value)


def preset_status_text(data):
    labels = ("个人质量词", "个人画风词", "预设画师串", "通用负面")
    lines = ["预设初始化：" + ("已完成" if data["initialized"] else "未完成（可选）")]
    for key, label in zip(presets.KEYS, labels):
        value = data[key]
        status = f"已预填（{len(value)} 字符）" if value else "未填写"
        lines.append(f"- {label}（{key}）：{status}")
    return "\n".join(lines)


def validate_presets(data):
    for key in presets.KEYS:
        value = data[key]
        if not value:
            continue
        try:
            if key != "artist":
                value = sentence_stops(normalize_commas(value))
            check(value, allow_artist=key == "artist", check_escapes=False)
        except ValueError as exc:
            raise ValueError(f"未保存，检查 {key} 字段。{exc}") from exc


def manage(args):
    if args.preset_status:
        return preset_status_text(presets.load())
    patch = None
    if args.save_presets is not None:
        src = args.save_presets
        raw = (sys.stdin.buffer.read().decode("utf-8-sig") if src == "-"
               else Path(src).read_text(encoding="utf-8-sig"))
        patch = presets.decode(raw)
        action, msg = "save", "已保存个人预设。"
    elif args.import_legacy is not None:
        patch = presets.legacy(args.import_legacy)
        action, msg = "save", "已导入旧版的非空预设。"
    elif args.restore_presets:
        action, msg = "restore", "已恢复预设备份。"
    elif args.clear_presets:
        action, msg = "clear", "已重置预设。上一份非空配置的本地备份仍保留。"
    else:
        action, msg = "skip", "已跳过首次引导。"
    data = presets.update(action, validate_presets, patch)
    return msg + "\n" + preset_status_text(data)


def choose_canvas(canvas=None):
    value = "方" if canvas is None else canvas.strip().lower()
    if value in ("方", "方的", "方形", "方图", "方版", "方板", "正方形", "square"):
        return 1024, 1024
    match = re.fullmatch(r"(横|竖|landscape|portrait)(?:板|版|图|向|的)?\s*([+-]\d{1,3})?", value)
    if not match:
        raise ValueError("画幅用方、横或竖，需要再拉长两格可用横+2 或竖+2")
    # Ordinary long edge = 1216. Fill the available short edge for this length.
    longest = 1216 + 64 * int(match[2] or 0)
    if not 1024 < longest <= 1024 * 1024 // 64:
        raise ValueError("此档位无法保持横竖方向与总面积限制")
    shortest = (1024 * 1024 // longest // 64) * 64
    if match[1] in ("横", "landscape"):
        return longest, shortest
    return shortest, longest


def canvas_note(args):
    width, height = choose_canvas(args.canvas)
    direction = "横图" if width > height else "竖图" if width < height else "方图"
    extra = ""
    if args.size_reason is not None:
        reason = args.size_reason.strip().rstrip("。！!，, ")
        if not reason or any(c in reason for c in "\n\r。！？?!`"):
            raise ValueError("--size-reason 只写一句简短的构图理由，不带尺寸、换行或代码围栏")
        extra += "，" + reason
    return f"**建议尺寸 {width} × {height}（宽 × 高）**，{direction}{extra}。"


def design_header(raw):
    """Render an optional one-line JSON art brief. Keep prose out of copyable fields."""
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("--design 要求输入首行为完整的 JSON 画面说明") from exc
    keys = {"title", "subtitle", "idea", "scene", "layout", "palette"}
    if not isinstance(obj, dict) or set(obj) - keys:
        raise ValueError("画面说明仅支持 title、subtitle、idea、scene、layout、palette")

    def plain(s):
        if not isinstance(s, str) or not s.strip() or re.search(r"[\r\n]|```|【正面】|【负面】", s):
            raise ValueError("说明、表格单元格与标题要写成单行非空文字")
        return s.strip()

    title = plain(obj.get("title")).strip("《》").strip()
    if not title:
        raise ValueError("作品名不能为空")
    parts = [f"## 《{title}》"]
    if obj.get("subtitle"):
        parts.append(f"*{plain(obj['subtitle'])}*")
    if obj.get("idea"):
        parts.insert(0, plain(obj["idea"]))
    scene = obj.get("scene")
    if isinstance(scene, str):
        scene = [scene]
    if not isinstance(scene, list) or not scene:
        raise ValueError("scene 填画面故事，可用多段文字")
    parts.extend(plain(line) for line in scene)
    for field, label, head in (("layout", "构图设计", "区域 | 内容"), ("palette", "配色", "色彩 | 色值")):
        pairs = obj.get(field)
        if not isinstance(pairs, list) or not pairs:
            raise ValueError(f"{field} 应提供至少一行两列数据")
        rows = [f"| {head} |", "|---|---|"]
        for pair in pairs:
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError(f"{field} 每一行都应有两列")
            key, value = [plain(cell).replace("|", r"\|") for cell in pair]
            if field == "palette":
                if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
                    raise ValueError("配色表的色值须为 #RRGGBB")
                value = f"`{value.upper()}`"
            rows.append(f"| {key} | {value} |")
        parts.extend([f"### {label}", "\n".join(rows)])
    return "\n\n".join(parts)


def normalize_commas(text):
    """Unify full-width Chinese commas to ASCII commas in prompt fields (never --text or --lock-uc)."""
    if "，" not in text:
        return text
    return re.sub(r"，(?=\S)", ", ", text).replace("，", ",")


def style_for(args):
    if args.style is not None:
        return args.style.strip()
    if args.no_style:
        return ""
    return args.saved["style"]


def artist_for(args):
    if args.artist is not None:
        return args.artist.strip()
    if args.no_artist:
        return ""
    return args.saved["artist"]


def uc(source, backlit=False, allow=()):
    skip = {norm(s) for s in allow}
    if backlit:
        skip.add("backlighting")
    return filter_items(source, skip, norm)


def sentence_stops(field):
    """Move sentence-final periods outside :: while preserving dot-ending tags and digit guards."""
    def move(match):
        weight, phrase, outside, comma = match.groups()
        text = phrase.rstrip()
        trailing_ws = phrase[len(text):]
        if not outside and not text.endswith("."):
            return match[0]
        if not outside:
            last_item = text.rsplit(",", 1)[-1].strip()
            if is_known_dot_tag(last_item) or " " not in last_item:
                return match[0]
        stem = text.rstrip(".")
        dots = outside or text[len(stem):]
        if not dots:
            return match[0]
        if not stem.strip():
            raise ValueError("空权重段")
        inner = stem.rstrip()
        decimal_sentence = (text.endswith(".") and re.search(r"\s-?\d+\.\d+$", inner))
        if ((trailing_ws or len(stem) > len(inner) or decimal_sentence)
                and re.search(r"(?:^|\s)-?\d+(?:\.\d+)?$", inner)):
            inner += " "
        # A period replaces a list comma. Keep the next clause separate.
        following = field[match.end():match.end() + 1]
        gap = " " if following and not following.isspace() and following not in ",.;:!?\"')]}、" else ""
        return f"{weight}::{inner}::{dots}{gap}"

    return WEIGHT_END.sub(move, field)


def uc_items(value):
    """Read items from non-nested presets without changing their spelling."""
    plain = "\n".join(ungroup(line, lambda m: m[2]) for line in value.splitlines())
    return [part.strip() for part in re.split(r"[,，\n]", plain) if part.strip()]


def norm(word):
    word = word.replace(r"\(", "(").replace(r"\)", ")").replace("’", "'")
    return " ".join(word.casefold().replace("_", " ").split())


def positive_tags(field):
    """Only complete comma-delimited tags count. Ignore zero/negative weights."""
    tags = set()
    for line in field.splitlines():
        line = re.sub(r"^\s*Character\s+\d+\s*:\s*", "", line, flags=re.I)
        line = ungroup(line, lambda m: m[2] if Decimal(m[1]) > 0 else "")
        tags.update(norm(t) for t in line.split(",") if t.strip())
    return tags


def select_lines(body, args):
    materials = args.materials == "on" or (args.materials == "auto" and args.density != "simple")
    options = {"@material": materials, "@detail": args.density == "detailed"}
    result = []
    for line in body.splitlines():
        key = line.strip().split(None, 1)
        tag = key[0].lower() if key else ""
        if tag in options:
            if len(key) != 2:
                raise ValueError("可选行标记后缺少内容")
            if options[tag]:
                result.append(key[1])
        else:
            result.append(line)
    return re.sub(r"\n(?:[ \t]*\n){2,}", "\n\n", "\n".join(result)).strip()


def check_options(args):
    if (args.no_size or args.content_only) and (args.canvas is not None or args.size_reason is not None or args.size_only):
        raise ValueError("不输出尺寸时请移除尺寸选项")
    if args.size_only and (args.body is not None or args.design):
        raise ValueError("--size-only 只计算尺寸，不接收正文")
    if args.style is not None and not args.style.strip():
        raise ValueError("画风不能为空，需要省略时用 --no-style")
    if args.artist is not None and not args.artist.strip():
        raise ValueError("画师串不能为空，需要省略时用 --no-artist")
    if args.quality is not None and not args.quality.strip():
        raise ValueError("质量词不能为空，需要省略时用 --no-quality")
    if args.uc is not None:
        if args.medium or args.content_only or args.lock_uc is not None:
            raise ValueError("--uc 不能与 --medium、--content-only 或 --lock-uc 合用")
        if not args.uc.strip():
            raise ValueError("本次负面不能为空，省略负面请用 --medium")
        args.saved["uc"] = args.uc.strip()
    if args.medium or args.content_only:
        if args.backlit or args.allow or args.add_uc or args.lock_uc is not None:
            raise ValueError("--medium 或 --content-only 不输出 UC，不能再设置 UC 参数")
    if args.lock_uc is not None and (args.backlit or args.allow or args.add_uc):
        raise ValueError("--lock-uc 不可搭配会改动负面的选项")
    if args.allow:
        base = normalize_commas(args.saved["uc"])
        if not base:
            raise ValueError("请先预填通用负面，或用 --uc 提供本次底串后再用 --allow")
        choices = {norm(x) for x in uc_items(base)}
        for term in args.allow:
            key = norm(term)
            if not key:
                raise ValueError("--allow 不能为空")
            if key not in choices:
                near = difflib.get_close_matches(key, sorted(choices), n=1)
                hint = f"，是否想移除 {near[0]}？" if near else ""
                raise ValueError(f"--allow 未在通用负面中找到 {term!r}" + hint)


def check(field, *, allow_artist=False, check_escapes=True):
    """Guard common mistakes for new, non-nested numeric weights only."""
    if not allow_artist and re.search(r"(?i)\bartist\s*:", field):
        raise ValueError("正文与人物栏不写入画师串；个人画师串请存入个人预设或通过 --artist 传入")
    if re.search(r"(?i)\brating\s*:(?!:)", field):
        raise ValueError("新稿不能包含 rating: 评级")
    if re.search(r"(?i)-0\.8(?:0*)::\s*feet\s*::", field):
        raise ValueError("请移除旧样本尾词 -0.8::feet::")
    if check_escapes and re.search(r"(?<!\\)\\[()]", field):
        raise ValueError("NAI V5 无需反斜杠转义括号，请移除 \\( 或 \\)")
    check_weights(field)
    if re.search(r"\([^()\n]+:\s*-?\d+(?:\.\d+)?\s*\)", field):
        raise ValueError("请先把 (词:权重) 改写为 NAI 数字权重")
    if re.search(r"/\*|\*/|```|<lora:", field, re.I):
        raise ValueError("请检查混入的注释、代码围栏或其他前端语法")


def block(label, body):
    return f"**{label}**\n\n```text\n{body}\n```"


def misplaced(field):
    # A literal box of watercolor paints in the scene is not an art direction.
    plain = "\n".join(ungroup(line, lambda m: m[2]) for line in field.splitlines())
    for line in plain.splitlines():
        line = re.sub(r"^\s*Character\s+\d+\s*:\s*", "", line, flags=re.I)
        for word in line.split(","):
            if DEDICATED.fullmatch(norm(word).rstrip(".")):
                return word.strip()
    return None


# Related terms are suggestions for human review. Never auto-edit the preset.
RELATED_UC = (
    (r"\b(watercolor|watercolour|ink painting|ink wash|sumi-e|gouache|oil painting|impasto|traditional media)\b",
     ("traditional media", "brush strokes", "textured")),
    (r"\b(engraving|woodcut|woodblock print|linocut|etching|cross-hatching|hatching)\b",
     ("hatching", "cross-hatching", "black outline", "traditional media")),
    (r"\b(flat color|flat colors|flat shading|flat design|graphic design|minimalism|simple illustration|vector art)\b",
     ("simple illustration", "flat color", "flat shading", "no shadow")),
    (r"\b(cel shading|cel animation)\b", ("cel shading", "flat shading")),
    (r"\b(pencil|sketch|rough lines|sketchy lines)\b", ("pencil", "sketch", "rough lines", "sketchy lines")),
    (r"\b(film grain|film photography|analog photography|analogue photography|35mm film)\b",
     ("film grain", "chromatic aberration")),
    (r"\b(halftone|screen printing|screenprint|risograph|printmaking)\b", ("halftone", "textured")),
    (r"\b(shadowless|no shadow)\b", ("no shadow",)),
    (r"\b(character sheet|reference sheet|multiple views|turnaround|model sheet)\b", ("multiple views", "frame")),
)


def related_conflicts(style, positive, negative):
    styles = positive_tags(style)
    # Include scene-level layout requests but avoid classifying props as media.
    cues = styles | (positive & {"character sheet", "reference sheet", "multiple views", "turnaround",
                                "model sheet", "shadowless", "no shadow", "simple illustration", "flat color"})
    found = set()
    for pattern, items in RELATED_UC:
        if any(re.search(pattern, cue) for cue in cues):
            found.update(items)
    if "painterly" in styles:
        found.update(("traditional media", "brush strokes", "textured"))
    return sorted((found & negative) - positive)


def recap_text(text):
    text = WEIGHT.sub(r"\2", text)
    text = re.sub(r"(?i)\bCharacter\s+\d+\s*:?\s*", " ", text)
    return " ".join(re.findall(r"\w+", norm(text)))


def check_structure(body, args):
    # The last line is the only special part. Scene paragraphs may merge or split.
    if not body.strip():
        raise ValueError("正文为空")
    before, sep, last = body.strip().rpartition("\n")
    tail = last.strip()
    groups = WEIGHT.findall(tail)
    all_weights = bool(groups) and not WEIGHT_END.sub("", tail).strip(" ,\t")
    if args.no_recap or (args.free_form and (not all_weights or not before.strip())):
        return body.strip(), ""
    if not all_weights or not sep or not before.strip():
        raise ValueError("请在画面正文后另起一行写轻加权复述。需要省略时用 --no-recap")
    if not 1 <= len(groups) <= 4:
        raise ValueError("尾行允许 1–4 项，常规用 2–4 项")
    if any(not Decimal("1.05") <= Decimal(weight) <= Decimal("1.4")
           or not phrase.strip() for weight, phrase in groups):
        raise ValueError("复述权重须在 1.05 到 1.4 之间（含两端），内容不能为空")
    prior = " " + recap_text(before) + " "
    words = {norm(item) for item in uc_items(before)}
    literal = norm(WEIGHT.sub(r"\2", before))
    for _, group in groups:
        for term in group.split(","):
            canonical = recap_text(term)
            raw = norm(term)
            if not raw:
                raise ValueError("复述组中有空项")
            if raw in words:
                continue
            if raw and raw.endswith(".") and is_known_dot_tag(term):
                valid = re.search(r"(?<![\w.])" + re.escape(raw) + r"(?![\w.])", literal)
            elif not canonical:
                valid = False
            else:
                valid = " " + canonical + " " in prior
            if not valid:
                raise ValueError(f"复述须沿用前文的词或连续短语，请核对 {term.strip()!r}")
    return before.rstrip(), tail


def verify_tags(parts, *, strict=False):
    """One local batch call for the selected draft. Keep lookup diagnostics off the final copy."""
    child = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(Path(__file__).with_name("lookup.py")),
         "batch", "--v5", "--issues-only", *([] if strict else ["--warn-missing"]), "-"],
        input="\n".join(parts).encode("utf-8"), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    sys.stderr.write(child.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n"))
    return child.returncode


def assemble(args, tag_parts=None):
    check_options(args)
    if args.size_only:
        return canvas_note(args)
    if args.body is None:
        raise ValueError("请传 --body - 或已有草稿路径。单查尺寸用 --size-only")
    draft = (sys.stdin.buffer.read().decode("utf-8-sig") if str(args.body) == "-"
             else args.body.read_text(encoding="utf-8-sig"))
    header = ""
    if args.design:
        head_row, _, draft = draft.lstrip().partition("\n")
        header = design_header(head_row)
    body = sentence_stops(normalize_commas(select_lines(draft, args)))
    saved_style = args.saved["style"]
    saved_quality = args.saved["quality"]
    style = "" if args.content_only else sentence_stops(normalize_commas(style_for(args)))
    artist = "" if args.content_only else artist_for(args)
    quality = "" if args.content_only or args.no_quality else sentence_stops(normalize_commas(
        args.quality.strip() if args.quality is not None else saved_quality))
    characters = [sentence_stops(normalize_commas(c)) for c in args.character]
    additions = []
    if args.simple_quality and quality:
        quality = filter_items(quality, {"ultra complexity", "highly detailed"}, norm)
    # Reuse the same known style only once, even in a revision without a recap.
    for known in (saved_style, style):
        if known and body.endswith("\n\n" + known):
            body = body[:-(len(known) + 2)].rstrip()
            break
    if "\n\n" in body:
        before, tail = body.rsplit("\n\n", 1)
        for known in (saved_style, style):
            suffix = "\n\n" + known
            if known and before.endswith(suffix):
                body = before[:-len(suffix)] + "\n\n" + tail
                break
    if not body:
        raise ValueError("正文为空")
    if re.search(r"(?i)(?<!\w)text\s*:(?!:)", body):
        raise ValueError("请用 --text 单独传入画内原字")
    if args.text and any(not t.strip() or "```" in t for t in args.text):
        raise ValueError("画内文字不能为空或含有代码围栏")
    if args.no_people and characters:
        raise ValueError("无人场景和人物栏冲突")
    for field in (body, *characters):
        check(field)
    if style:
        check(style, check_escapes=args.style is not None)
    if quality:
        check(quality, check_escapes=args.quality is not None)
    if artist:
        check(artist, allow_artist=True, check_escapes=False)
    scene, tail = check_structure(body, args)
    word = misplaced(body)
    if word:
        raise ValueError(f"请将 {word!r} 对应的画风或质量修饰移到 --style 或 --quality")
    if any(not c.strip() or misplaced(c) for c in characters):
        raise ValueError("人物串应为非空的角色内容，不含画风或质量词")

    rendered = "\n\n".join(x for x in (scene, style, tail) if x)
    positive = positive_tags("\n".join((rendered, quality, *characters)))
    if args.text and "no text" in positive:
        raise ValueError("正文同时要求文字并排除了 text")
    output = ["**【正面】**", block("通用词", rendered)]
    if artist:
        output.append(block("画师串", artist))
    if quality:
        output.append(block("质量词", quality))
    if args.text:
        output.append(block("画内文字", "Text: " + "\n\n".join(args.text)))

    if header:
        output.insert(0, header)
    uc_notes, warnings = [], []
    negative = ""
    if not args.medium and not args.content_only:
        if args.lock_uc is not None:
            negative = (Path(args.lock_uc).read_text(encoding="utf-8-sig").strip()
                        if args.lock_uc else args.saved["uc"])
            if not negative:
                raise ValueError("锁定 UC 文件或预填的通用负面为空")
        else:
            uc_base = sentence_stops(normalize_commas(args.saved["uc"]))
            check(uc_base, check_escapes=False)
            backlit = args.backlit or "backlighting" in positive
            negative = uc(uc_base, backlit, args.allow)
            remaining = {norm(term) for term in uc_items(negative)}
            removed = [term for term in uc_items(uc_base)
                       if norm(term) not in remaining]
            if removed:
                uc_notes.append("移除 " + "、".join(f"`{t}`" for t in removed))
            for raw in args.add_uc:
                item = sentence_stops(normalize_commas(raw.strip().rstrip(",").strip()))
                if not item or len(item.splitlines()) != 1 or item.startswith(","):
                    raise ValueError("--add-uc 需要一行非空的排除项或加权组")
                check(item)
                items = [norm(term) for term in uc_items(item)]
                if not items or len(items) != len(set(items)) or remaining.intersection(items):
                    raise ValueError("--add-uc 排除项为空或与现有 UC 重复，请核对")
                if "backlighting" in items and backlit:
                    raise ValueError("逆光画面不能再通过 --add-uc 排除 backlighting")
                remaining.update(items)
                additions.append(item)
                negative = (negative + "\n" if negative else "") + item + ("" if item.endswith("::.") else ",")
            if additions:
                uc_notes.append("追加 " + "、".join(f"`{t}`" for t in additions))
            if negative:
                check(negative, check_escapes=False)
        ban = positive_tags(negative) if negative else set()
        overlap = positive & ban
        candidates = related_conflicts(style, positive, ban) if ban else []
        if candidates:
            warnings.append("请结合媒介复核 UC，未自动改动 " + "、".join(candidates))
        if overlap:
            warnings.append("正负面有同名标签，请核对实际作用范围：" + "、".join(sorted(overlap)))
        if negative:
            output.append(block("【负面】", negative))
    for i, char in enumerate(characters, 1):
        output.append(block(f"【人物串 {i}】", char))
    if uc_notes and not args.no_uc_note:
        output.append("UC 已" + "，".join(uc_notes) + "。")
    if not args.no_size and not args.content_only:
        output.append(canvas_note(args))
    if any(re.fullmatch(r"score \d+.*", t) for t in positive):
        warnings.append("发现历史 score 评分词，请核对")
    quality_words = [norm(t) for t in uc_items(quality)]
    if len(quality_words) != len(set(quality_words)):
        warnings.append("质量栏有重复项，请核对")
    if not args.content_only and not args.no_presets and not args.saved["initialized"]:
        print("NOTE 尚未完成首次预设预填，可先请用户提供个人质量词、画风词、预设画师串和通用负面。", file=sys.stderr)
    for warning in warnings:
        print("WARN " + warning, file=sys.stderr)
    if tag_parts is not None:
        # Saved presets, artist strings, explanatory text, frozen UC and on-image lettering are not new tags.
        tag_parts.append(body)
        tag_parts.extend(characters)
        if args.style is not None and style and style != saved_style:
            tag_parts.append(style)
        if args.quality is not None and quality and quality != saved_quality:
            tag_parts.append(quality)
        if args.uc is not None and negative:
            tag_parts.append(negative)
        else:
            tag_parts.extend(additions)
    if args.lint:
        count = len(re.split(r"\n(?:[ \t]*\n)+", scene))
        recap = len(WEIGHT.findall(tail))
        scope = "未做语义判断或查库。" if tag_parts is None else "另列查词结果，语义需复核。"
        print(f"正文 {count} 块，复述 {recap} 项，人物栏 {len(characters)} 个，"
              f"提示 {len(warnings)} 条。{scope}", file=sys.stderr)
    return "\n\n".join(output)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mgmt = p.add_mutually_exclusive_group()
    mgmt.add_argument("--preset-status", action="store_true", help="查看 4 项个人预设是否已完成预填")
    mgmt.add_argument("--save-presets", metavar="JSON_OR_-",
                      help="从标准输入(-)或文件读取 JSON 预填 personal presets（quality/style/artist/uc）")
    mgmt.add_argument("--skip-presets", action="store_true", help="暂不预填个人预设，标记已完成首次引导")
    mgmt.add_argument("--clear-presets", action="store_true", help="清空全部 4 项个人预设并重置初始化标记")

    mgmt.add_argument("--restore-presets", action="store_true", help="用上一次非空备份恢复个人配置")
    mgmt.add_argument("--import-legacy", metavar="ASSETS_DIR", help="显式导入旧版 assets 中的非空项")
    management = ("preset_status", "save_presets", "skip_presets", "clear_presets",
                  "restore_presets", "import_legacy")
    p.add_argument("--no-presets", action="store_true", help="本次跳过个人配置，不读取、不写入")
    p.add_argument("--uc", help="仅本次替换通用负面，不写入个人配置")
    p.add_argument("--body", type=Path, help="UTF-8 draft, use - for stdin. Omit preset and Text: block")
    p.add_argument("--design", action="store_true", help="read title, story and tables from an introductory JSON line")
    p.add_argument("--no-recap", action="store_true", help="allow no recap, append the style after the scene")
    p.add_argument("--canvas", help="方、横、竖。可按画面增加长边，如横+2，每格 64 像素")
    p.add_argument("--size-only", action="store_true", help="only print a recommended size")
    p.add_argument("--size-reason", help="short explanatory phrase for the last line")
    p.add_argument("--no-size", action="store_true", help="omit size for explicitly requested fragments or raw text")
    p.add_argument("--density", choices=("simple", "standard", "detailed"), default="standard",
                   help="choose draft density for optional detail and material lines")
    p.add_argument("--materials", choices=("auto", "on", "off"), default="auto",
                   help="include @material lines for on, or auto except in simple drafts")
    p.add_argument("--lock-uc", nargs="?", const="", metavar="FILE",
                   help="freeze a supplied UC file, or the saved default UC when no path is given")
    p.add_argument("--lint", action="store_true", help="write a short validation summary to stderr")
    p.add_argument("--check-only", action="store_true", help="只校验，不输出成稿。保留错误、警告和显式请求的摘要")
    p.add_argument("--verify-tags", action="store_true", help="排版时核词，离线缺词仅提示复核")
    p.add_argument("--strict-tags", action="store_true", help="启用核词，遇到 MISS 时返回 1 且不输出成稿")
    p.add_argument("--free-form", action="store_true", help="requested custom layout, comic or partial revision")
    p.add_argument("--content-only", action="store_true", help="omit style, artist, quality and UC")
    for key in ("style", "artist", "quality"):
        group = p.add_mutually_exclusive_group()
        group.add_argument("--" + key, help="replacement for this block only")
        group.add_argument("--no-" + key, action="store_true")
        if key == "quality":
            group.add_argument("--simple-quality", action="store_true", help="omit complexity and detail boosts")
    p.add_argument("--character", action="append", default=[], help="one character field, repeatable")
    p.add_argument("--text", action="append", default=[], help="exact visible text, in reading order")
    p.add_argument("--allow", action="append", default=[], help="remove one exact UC item only when needed, repeatable")
    p.add_argument("--add-uc", action="append", default=[], help="append a verified UC item or weighted group, repeatable")
    p.add_argument("--no-uc-note", action="store_true", help="omit the change note for prompt-only delivery")
    for flag in ("no-people", "backlit", "medium"):
        p.add_argument("--" + flag, action="store_true")
    args = p.parse_args()
    try:
        managing = (args.preset_status or args.save_presets is not None or args.clear_presets
                    or args.restore_presets or args.skip_presets or args.import_legacy is not None)
        if managing:
            if any(value != p.get_default(name) for name, value in vars(args).items() if name not in management):
                p.error("预设管理与排版参数须分开使用")
            print(manage(args))
            return 0
        args.saved = presets.blank() if args.no_presets or args.size_only or args.content_only else presets.load()
        if args.strict_tags:
            args.verify_tags = True
        if args.size_only and (args.check_only or args.verify_tags):
            p.error("--size-only 不能与草稿校验同用")
        parts = [] if args.verify_tags else None
        output = assemble(args, parts)
        if parts is not None:
            status = verify_tags(parts, strict=args.strict_tags)
            if status:
                return status
        if not args.check_only:
            print(output)
    except (ValueError, OSError, sqlite3.Error) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
