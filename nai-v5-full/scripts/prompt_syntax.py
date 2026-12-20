"""Small shared grammar for one-line, non-nested NovelAI numeric weights."""
import gzip
import re
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def literal_names():
    # Candidate spellings only. Actual matches still use the requested lookup scope.
    path = Path(__file__).resolve().parents[1] / "assets" / "literal_tags.txt.gz"
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return frozenset(stream.read().splitlines())


def name_key(text):
    value = text.strip().lower().replace("’", "'")
    raw = re.sub(r"\s+", "_", value)
    if "\\" in raw and raw in literal_names():
        return raw
    return raw.replace(r"\(", "(").replace(r"\)", ")")


def is_literal(text):
    return name_key(text) in literal_names()


WEIGHT = re.compile(r"(?<![\w.])(-?\d+(?:\.\d+)?)::(.*?)::")
WEIGHT_END = re.compile(WEIGHT.pattern + r"(\.*)(,?)")


def check_weights(field):
    for line in field.splitlines():
        if "::" not in line:
            continue
        end = 0
        for m in WEIGHT.finditer(line):
            if "::" in line[end:m.start()]:
                raise ValueError("权重缺少数字或闭合符")
            if end and end == m.start():
                raise ValueError("相邻权重组之间缺少分隔符（逗号或空格）")
            phrase = m[2]
            if not phrase.strip():
                raise ValueError("空权重段")
            # A bare trailing integer can belong to a title or be a tag itself.
            # A decimal following words is ambiguous with an unclosed second group.
            if ((re.search(r"\S\s+-?\d+\.\d+$", phrase)
                 and not is_literal(phrase.rsplit(",", 1)[-1]))
                    or (re.search(r"(?:^|\s)-?\d+(?:\.\d+)?$", phrase)
                        and re.match(r"[\w-]", line[m.end():]))):
                raise ValueError("检查相邻权重。句末小数属于原文时请在闭合 :: 前留空格")
            end = m.end()
        if "::" in line[end:]:
            raise ValueError("权重格式不完整，请核对开头数字与闭合 ::")


def ungroup(line, render):
    """Unwrap groups, keeping even whitespace-separated neighbours distinct."""
    pieces = []
    end = 0
    for m in WEIGHT_END.finditer(line):
        gap = line[end:m.start()]
        if end and not gap.strip() and line[end - 1] != ",":
            pieces.append(",")
        pieces.extend((gap, render(m)))
        if m[4] or m[3]:
            pieces.append(",")
        end = m.end()
    return "".join(pieces) + line[end:]


def filter_items(source, skip, norm):
    """Remove exact list items only. Preserve the rest, including weights and newlines."""
    if not source or not skip:
        return source

    def trim(line, nested=False):
        # Split only at top-level commas. An internal comma belongs to its weight.
        masked = list(line)
        if not nested:
            for m in WEIGHT.finditer(line):
                masked[m.start():m.end()] = "x" * len(m[0])
        positions = [i for i, ch in enumerate(masked) if ch in ",，"]
        start = 0
        kept = []
        for end in positions + [len(line)]:
            initial = start
            item = line[start:end]
            delim = line[end:end+1]
            start = end + 1
            if not item.strip():
                if not kept and not delim:
                    continue
                kept.append(item + delim)
                continue
            if norm(item) in skip:
                continue
            if not nested and "::" in item:
                def replace(m):
                    body = trim(m[2], True)
                    if not body.strip():
                        return ""
                    return m[1] + "::" + body + "::" + m[3]
                # Do not absorb the original top-level delimiter.
                changed = WEIGHT_END.sub(replace, item)
                if not changed.strip():
                    continue
                if changed != item:
                    item = changed.strip() if not kept else changed.rstrip()
            if not kept and initial:
                item = item.lstrip()
            kept.append(item + delim)
        out = "".join(kept)
        if out == line:
            return line
        if not line.rstrip().endswith((",", "，")):
            out = out.rstrip().rstrip(",，")
        return out

    result = []
    deleted = False
    for line in source.split("\n"):
        if not line.strip():
            if not (deleted and result and not result[-1].strip()):
                result.append(line)
            continue
        value = trim(line)
        deleted = not value.strip()
        if not deleted:
            result.append(value)
    return "\n".join(result).strip("\n")
