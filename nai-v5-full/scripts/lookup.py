"""离线查词及个人素材检索。--v5 适合写稿，--launcher 只认有在线自动补全记录的词。"""
import argparse
import gzip
import re
import sqlite3
import sys
from contextlib import closing
from pathlib import Path
from typing import NamedTuple

# Keep sibling modules importable even when invoked with python -I.
if __name__ == "__main__":
    sys.dont_write_bytecode = True
_scripts = str(Path(__file__).resolve().parent)
if _scripts not in sys.path:
    sys.path.insert(0, _scripts)
import presets
from prompt_syntax import check_weights, normalize_commas, split_subject, ungroup

ASSETS = Path(__file__).resolve().parents[1] / "assets"
DANBOORU = {"0": "general", "1": "artist", "3": "copyright", "4": "character", "5": "meta"}
CATEGORIES = {
    **DANBOORU, "7": "e621:general", "8": "e621:artist", "9": "e621:contributor",
    "10": "e621:copyright", "11": "e621:character", "12": "e621:species",
    "13": "e621:invalid", "14": "e621:meta", "15": "e621:lore",
    "role": "nai:role", "official": "nai:official", "phrase": "usage:phrase",
}
ROLE_WORDS = {"girl", "boy"}
# Only hints after a MISS. These are neither online hits nor formal aliases.
HINTS = {
    "bird's-eye_view": "bird's_eye_view", "birds_eye_view": "bird's_eye_view",
    "worm's-eye_view": "worm's_eye_view", "worms_eye_view": "worm's_eye_view",
    "top_lighting": "overlighting", "overhead_lighting": "overlighting",
    "high_angle": "from_above", "fisheye_lens": "fisheye",
}
SOURCES = ("launcher:autocomplete", "launcher:related", "launcher:ffdkj")
SCOPES = {"all": "合并词库", "danbooru": "Danbooru 分区", "launcher": "Launcher 补全快照", "v5": "V5 离线范围"}


class Hit(NamedTuple):
    name: str
    category: str
    posts: int
    source: str
    zh: str = ""
    ref: str = ""


def normalize(value):
    value = value.strip().lower().replace(r"\(", "(").replace(r"\)", ")").replace("’", "'")
    return re.sub(r"\s+", "_", value)


def _index_ready():
    idx = ASSETS / "tags_index.sqlite3"
    src_gz = ASSETS / "tags.tsv.gz"
    return idx.is_file() and (not src_gz.is_file() or idx.stat().st_mtime_ns >= src_gz.stat().st_mtime_ns)


def _open_tags_index():
    path = ASSETS / "tags_index.sqlite3"
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    db.execute("PRAGMA query_only=ON")
    db.execute("PRAGMA trusted_schema=OFF")
    return db


def tags(danbooru=False):
    with gzip.open(ASSETS / "tags.tsv.gz", "rt", encoding="utf-8") as f:
        for line in f:
            name, category, posts, *aliases = line.rstrip("\n").split("\t")
            if danbooru and category not in DANBOORU:
                continue
            yield name, category, int(posts), aliases


def tags_exact(keys, danbooru=False):
    """Fast indexed lookup for exact tag names and aliases; falls back to gzip scan."""
    if not keys:
        return [], {}
    if _index_ready():
        try:
            return _indexed_exact(keys, danbooru)
        except sqlite3.Error as exc:
            print(f"WARN 标签索引不可用，改查原始词库 ({exc})", file=sys.stderr)
    hits, alias_map = [], {}
    for name, category, posts, other in tags(danbooru):
        matches = keys.intersection(other)
        if name in keys or matches:
            hits.append((name, category, posts))
            for word in matches:
                alias_map.setdefault(word, set()).add(name)
    return hits, alias_map


def _indexed_exact(keys, danbooru):
    hits, alias_map = [], {}
    key_list = list(keys)
    with closing(_open_tags_index()) as db:
        found_names = set()
        for i in range(0, len(key_list), 400):
            chunk = key_list[i:i+400]
            ph = ",".join("?" for _ in chunk)
            for alias, target in db.execute(f"SELECT alias, name FROM aliases WHERE alias IN ({ph})", chunk):
                alias_map.setdefault(alias, set()).add(target)
                found_names.add(target)
        query_names = list(keys | found_names)
        cat_clause = " AND category IN ('0','1','3','4','5')" if danbooru else ""
        valid_names = set()
        for i in range(0, len(query_names), 400):
            chunk = query_names[i:i+400]
            ph = ",".join("?" for _ in chunk)
            for name, category, posts in db.execute(
                f"SELECT name, category, posts FROM tags WHERE name IN ({ph}){cat_clause}", chunk
            ):
                hits.append((name, category, posts))
                valid_names.add(name)
        if danbooru:
            alias_map = {k: (v & valid_names) for k, v in alias_map.items() if v & valid_names}
    return hits, alias_map


def tags_search(parts, danbooru=False):
    """Fast SQLite search for tags/aliases containing all keyword parts."""
    if _index_ready():
        try:
            yield from _indexed_search(parts, danbooru)
            return
        except sqlite3.Error as exc:
            print(f"WARN 标签索引不可用，改查原始词库 ({exc})", file=sys.stderr)

    def matches(value):
        return all(key in value for key in parts)
    for n, c, p, aliases in tags(danbooru):
        if matches(n) or any(matches(a) for a in aliases if a not in ROLE_WORDS):
            yield n, c, p


def _indexed_search(parts, danbooru):
    cat_clause = " AND category IN ('0','1','3','4','5')" if danbooru else ""
    where_name = " AND ".join(["instr(name, ?) > 0"] * len(parts))
    where_alias = " AND ".join(["instr(alias, ?) > 0"] * len(parts))
    with closing(_open_tags_index()) as db:
        matched_names = set()
        for (n,) in db.execute(f"SELECT name FROM tags WHERE {where_name}{cat_clause}", parts):
            matched_names.add(n)
        for alias, target in db.execute(f"SELECT alias, name FROM aliases WHERE {where_alias}", parts):
            if alias not in ROLE_WORDS:
                matched_names.add(target)
        if not matched_names:
            return
        name_list = list(matched_names)
        for i in range(0, len(name_list), 400):
            chunk = name_list[i:i+400]
            ph = ",".join("?" for _ in chunk)
            for row in db.execute(f"SELECT name, category, posts FROM tags WHERE name IN ({ph}){cat_clause}", chunk):
                yield row


def native_words():
    for word in sorted(ROLE_WORDS):
        yield Hit(word, "role", -1, "nai:role")
    path = ASSETS / "v5_terms.tsv"
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line or line.startswith("#"):
            continue
        kind, word, zh, ref = line.split("\t")
        if kind not in ("official", "phrase"):
            raise ValueError("V5 用语表来源类型异常")
        source = "nai:official" if kind == "official" else "usage:example"
        yield Hit(word, kind, -1, source, zh, ref)


def launcher(scope, keys=None, parts=None, zh=False):
    path = ASSETS / "launcher.sqlite3"
    if not path.is_file():
        raise ValueError("缺少 assets/launcher.sqlite3，请恢复补充库，或用 --snapshot 只查原库")
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        if db.execute("PRAGMA user_version").fetchone()[0] != 1:
            raise ValueError("补充库版本不匹配，请核对脚本和词库是否成套")
        sql = ("SELECT name, ac_cat, ac_n, rel_cat, rel_n, cn_cat, cn_n, zh FROM terms WHERE "
               + ("ac_cat IS NOT NULL AND " if scope == "launcher" else ""))
        if keys is not None:
            values = list(keys)
            groups = [values[i:i+400] for i in range(0, len(values), 400)]
            queries = [("name IN (" + ",".join("?" for _ in g) + ")", g) for g in groups]
        elif zh:
            queries = [("(instr(zh,?)>0 OR instr(name,?)>0)", [parts[0], normalize(parts[0])])]
        else:
            queries = [(" AND ".join(["instr(name,?)>0"] * len(parts)), parts)]
        for where, values in queries:
            for row in db.execute(sql + where, values):
                # A related result never promotes an entry to a direct autocomplete.
                slot = 0 if row[1] is not None else 1 if row[3] is not None else 2
                name = row[0]
                gloss = row[7] if row[7] and row[7] != name else ""
                yield Hit(name, str(row[1+2*slot]), row[2+2*slot], SOURCES[slot], gloss)


def priority(hit):
    if hit.category in ("role", "official"):
        return 0
    if hit.category in DANBOORU:
        return 1
    return 2 if hit.category == "phrase" else 3


def combine(pool, hit):
    old = pool.get(hit.name)
    if old is None or priority(hit) < priority(old):
        pool[hit.name] = hit
    elif hit.source in SOURCES and priority(hit) == priority(old):
        # Preserve the snapshot and its aliases on disk. Use the newer evidence here.
        pool[hit.name] = hit


def describe(hit):
    count = hit.posts if hit.posts >= 0 else "-"
    name = hit.name
    extra = ""
    if 0 <= hit.posts < 100:
        extra += "  rarity=low"
    if hit.zh:
        extra += f"  zh={hit.zh}"
    if hit.ref:
        extra += f"  ref={hit.ref}"
    if name == "over_shoulder":
        extra += "  提醒=肩上扛物，过肩机位可用 over the shoulder shot 补句"
    if hit.category == "phrase":
        extra += "  用法=仅作短语参考"
    return (f"{name}  cat={CATEGORIES[hit.category]}  posts={count}  source={hit.source}"
            f"{extra}  copy={name.replace('_', ' ')}")


def base_hit(name, category, posts):
    return Hit(name, category, posts, "danbooru" if category in DANBOORU else "e621")


def lookup_hits(keys, scope, snapshot=False):
    aliases = {key: set() for key in keys}
    pool = {}
    original = set()
    if scope != "launcher":
        found_tags, alias_map = tags_exact(keys, danbooru=(scope != "all"))
        for name, category, posts in found_tags:
            combine(pool, base_hit(name, category, posts))
            original.add(name)
        for word, targets in alias_map.items():
            if word in aliases:
                aliases[word].update(targets)
    if not snapshot:
        hints = {HINTS[k] for k in keys if k in HINTS}
        for hit in launcher(scope, keys=keys | original | hints):
            combine(pool, hit)
        if scope in ("all", "v5"):
            for hit in native_words():
                if hit.name in keys:
                    combine(pool, hit)
            for word in keys:
                if re.fullmatch(r"year_[0-9]{4}", word):
                    combine(pool, Hit(word, "official", -1, "nai:official", "年份参数", "doc"))
    return pool, aliases, original


def character_names(words):
    """Resolve only unambiguous V5 character tags, not titles or lookalike general tags."""
    keys = {normalize(word) for word in words}
    pool, aliases, original = lookup_hits(keys, "v5")
    result = {}
    for key in keys:
        hit = pool.get(key)
        targets = aliases[key] - {key}
        if hit is None and len(targets) == 1:
            hit = pool.get(next(iter(targets)))
        elif hit and key not in original and targets:
            continue
        if hit and hit.category == "4":
            result[key] = hit.name.replace("_", " ")
    return result


def exact(words, scope="all", compact=False, snapshot=False, issues_only=False):
    requests = {}
    for item in words:
        item = item.strip()
        if not item:
            continue
        prefix, sep, term = item.partition(":")
        is_artist = bool(sep and prefix.lower() == "artist")
        requests[item] = (normalize(term if is_artist else item), is_artist)
    keys = {key for key, _ in requests.values()}
    pool, aliases, original = lookup_hits(keys, scope, snapshot)
    missed = 0
    common = []
    roles = []
    for label, (word, artist) in requests.items():
        if word in ROLE_WORDS and not artist and scope != "launcher":
            if issues_only:
                roles.append(word)
            else:
                print(f"NAI {label}  cat=nai:role  posts=-  source=nai:role  copy={word}")
            continue
        hit = pool.get(word)
        candidates = [pool[w] for w in aliases[word] if w != word and w in pool]
        if artist:
            if hit and hit.category not in ("1", "8"):
                hit = None
            candidates = [h for h in candidates if h.category in ("1", "8")]
        # Flag collisions between a newly seen canonical name and an old alias.
        if hit and (word in original or hit.category in ("official", "role")):
            candidates = []
        elif hit:
            candidates = [h for h in candidates if priority(h) <= priority(hit)]
        candidates.sort(key=lambda h: (priority(h), -h.posts, h.name))
        found = ([hit] if hit else []) + candidates
        if not found:
            area = ("原库 " if snapshot else "") + SCOPES[scope]
            print(f"MISS {label}  (仅{area}未命中)")
            hint = pool.get(HINTS.get(word)) if not (artist or snapshot) else None
            if hint:
                print("SUGGEST  可另核 " + describe(hint))
            missed += 1
            continue
        if ((compact or issues_only) and len(found) == 1 and hit and hit.category == "0" and hit.posts >= 100
                and word in original and word != "over_shoulder"):
            common.append(hit.name.replace("_", " "))
            continue
        if len(found) > 1:
            status = "AMBIGUOUS"
        elif not hit:
            status = "ALIAS"
        elif hit.category == "official":
            status = "NAI"
        elif hit.category == "phrase":
            status = "PHRASE"
        else:
            status = "OK"
        note = "  提醒=回头动作，非过肩机位" if word == "over_the_shoulder" else ""
        separator = " | 旧别名指向 " if hit and candidates else " | "
        print(f"{status} {label}{note} -> " + separator.join(map(describe, found)))
    if issues_only and (common or roles):
        counts = [f"general={len(common)}"] if common else []
        if roles:
            counts.append("nai:role=" + ",".join(roles))
        print("OK " + "  ".join(counts))
    elif common:
        print(f"OK general={len(common)}  copy=" + ", ".join(common))
    if missed and not issues_only:
        print("MISS 只说明当前范围未命中。普通缺词可用本地词或短句，无需逐词联网。", file=sys.stderr)
    return int(bool(missed))


def search(term, limit, scope="all", snapshot=False):
    keys = [key for key in normalize(term).split("_") if key]
    if not keys:
        return 1

    def matches(value):
        return all(key in value for key in keys)

    pool = {}
    if scope != "launcher":
        for n, c, p in tags_search(keys, danbooru=(scope != "all")):
            combine(pool, base_hit(n, c, p))
    if not snapshot:
        for hit in launcher(scope, parts=keys):
            combine(pool, hit)
        if scope in ("all", "v5"):
            for hit in native_words():
                if matches(hit.name):
                    combine(pool, hit)
    target = normalize(term)
    ranked = sorted(pool.values(), key=lambda h: (h.name != target, priority(h), -h.posts, h.name))
    for hit in ranked[:limit]:
        print(describe(hit))
    return int(not ranked)


def chinese(term, limit, scope="all", snapshot=False):
    word = term.strip().lower()
    if not word:
        return 1
    pool = {}
    if snapshot:
        lines = (ASSETS / "zh.tsv").read_text(encoding="utf-8-sig").splitlines()
        found = [s for s in lines if word in s.lower()]
        for line in found[:limit]:
            print(line)
        return int(not found)
    for hit in launcher(scope, parts=[word], zh=True):
        combine(pool, hit)
    if scope in ("all", "v5"):
        for hit in native_words():
            if word in hit.zh.lower() or normalize(word) in hit.name:
                combine(pool, hit)
    # Old hand-written glosses alone do not constitute a tag confirmation.
    old = {}
    if scope != "launcher":
        for line in (ASSETS / "zh.tsv").read_text(encoding="utf-8-sig").splitlines():
            if not line.strip():
                continue
            key, gloss, mode = line.split("\t")
            if word in gloss.lower() or normalize(word) in key.lower():
                old[key] = (gloss, mode)
        if old:
            for hit in launcher(scope, keys=set(old)):
                combine(pool, hit)
        if scope in ("all", "v5"):
            for hit in native_words():
                if hit.name in old:
                    combine(pool, hit)
        missing = set(old) - set(pool)
        if missing:
            for name, category, posts in tags_exact(missing, danbooru=scope != "all")[0]:
                if name in missing:
                    combine(pool, base_hit(name, category, posts))

    def ranking(name):
        h = pool.get(name)
        gloss = h.zh.lower() if h else ""
        labels = {gloss, old.get(name, ("", ""))[0].lower()}
        # A title suffix like 角色(作品) must not demote a better-attested character.
        full = name == normalize(word) or any(re.split(r"[(（]", t)[0].strip() == word for t in labels)
        # Demote artist tags when zh.tsv only listed the word as a general visual gloss (e.g. grain).
        artist_mismatch = bool(h and h.category in ("1", "8") and name in old and old[name][1] == "0")
        return (artist_mismatch, not full, h is None, h.category == "phrase" if h else False,
                -(h.posts if h else -1), name)

    ordered = sorted(pool.keys() | old.keys(), key=ranking)
    for name in ordered[:limit]:
        old_text = ""
        if name in old and (name not in pool or old[name][0] != pool[name].zh):
            old_text = f"原译={old[name][0]}  "
        if name in pool:
            print(old_text + describe(pool[name]))
        else:
            print(f"GLOSS {name}  {old_text}source=zh.tsv  仅译名，需另核标签")
    return int(not ordered)


def add_scopes(p):
    for key, desc in (("danbooru", "只查动漫分区及 Launcher 的 Danbooru 数据"),
                      ("v5", "动漫分区、Launcher、NAI 官方词及独立标记的用例短语，跳过 e621"),
                      ("launcher", "只查 Launcher 在线自动补全返回过的正式名称，排除仅关联或仅翻译项"),
                      ("snapshot", "只查原始离线快照，可与 --danbooru 合用")):
        p.add_argument("--" + key, action="store_true", default=argparse.SUPPRESS, help=desc)


def pasted_fields(content, no_presets=False):
    """Keep only payloads from a rendered reply, excluding saved user presets."""
    blocks = re.findall(
        r"(?im)^(?:\*\*([^\r\n*]+)\*\*[ \t]*\n(?:[ \t]*\n)*)?"
        r"[ \t]*```(?:text|plaintext)?[ \t]*\n([\s\S]*?)^[ \t]*```[ \t]*$",
        content,
    )
    if not blocks:
        return content

    # Exact rendered fields only. A raw draft may legitimately contain any preset substring.
    saved = presets.blank() if no_presets else presets.load()
    fields = {"【负面】": saved["uc"], "质量词": saved["quality"]}
    style = saved["style"]
    result = []
    omitted = 0
    for label, body in blocks:
        if label == "画内文字":
            print("TEXT  画内原字另核", file=sys.stderr)
            continue
        if label == "画师串":
            print("PRESET  画师串按预设原样保留", file=sys.stderr)
            continue
        if label in fields and fields[label] and body.strip() == fields[label]:
            omitted += 1
            continue
        if label == "通用词" and style:
            paragraphs = body.strip().split("\n\n")
            pos = -2 if len(paragraphs) > 1 and re.match(r"^-?\d+(?:\.\d+)?::", paragraphs[-1]) else -1
            if len(paragraphs) > 1 and paragraphs[pos] == style:
                del paragraphs[pos]
                omitted += 1
                body = "\n\n".join(paragraphs)
        result.append(body)
    if omitted:
        print("PRESET  仅跳过完整匹配的已保存栏位或画风段", file=sys.stderr)
    return "\n".join(result)


# Preserve introductory clauses ("On the left, her cheek ...") without
# swallowing unrelated tags before them. Unclear comma fields stay checkable.
PROSE_LEAD = re.compile(
    r"^(?!.*_)(?:(?:on|in|at|to|from|near) the (?:left|right|center|centre|distance|foreground|background)$"
    r"|(?:she|he|they|we|it|while|when|although|and|but|with) "
    r"|(?:the|a|an|her|his|their|its) .+ (?:is|are|was|were|has|have|had|will|can)\b"
    r"|character \d+\b)", re.I,
)


PREP_CLAUSE = re.compile(
    r"^(?!.*_)(?:on|in|at|to|from|near|behind|beside|below|above|between|under|across|through|"
    r"along|around|inside|outside|against|beyond|past|toward|towards|with|without|after|before|during)\s+",
    re.I,
)


def unwrap_weight(match, is_literal):
    """ungroup() supplies separators. Keep lexical dots even inside a group."""
    text = match[2].strip()
    if not match[3] and re.match(r"(?i)^(she|he|they|it|we)\s+.+\s+\d+$", text) and not is_literal(text):
        return text + "."
    if not match[3] or text.endswith(".") or is_literal(split_subject(text)[1]):
        return text
    return text + ("." if " " in text else "")


def draft_fragments(line, is_literal):
    """Yield (piece, is_sentence) after unwrapping weights, keeping aligned tag prefixes."""
    chunks = [piece.strip() for piece in re.split(r"[,，]", line) if piece.strip()]
    first = 0
    for end, piece in enumerate(chunks):
        if not re.search(r"""[.!?。！？]["'”’)]*$""", piece):
            continue
        if is_literal(piece) or is_literal(split_subject(piece)[1]):
            continue
        start = end
        while start > first:
            prev = chunks[start - 1]
            if is_literal(prev):
                break
            if PROSE_LEAD.match(prev):
                start -= 1
                continue
            cur = chunks[start].lstrip("\"'“‘(")
            if cur and cur[0].islower() and "_" not in prev:
                if re.match(r"^[A-Z][a-zA-Z'’\-]*(?:\s+[a-zA-Z0-9'’\-]+)+$", prev):
                    start -= 1
                    break
                if start - 1 == first and re.match(r"^[A-Z][a-z]+$", prev):
                    start -= 1
                    break
                if PREP_CLAUSE.match(prev):
                    start -= 1
                    continue
            break
        sentence = ", ".join(chunks[start:end + 1])
        if not re.search(r"[a-zA-Z]{2,}\s", sentence):
            continue
        for tag in chunks[first:start]:
            yield tag, False
        yield sentence, True
        first = end + 1
    for tag in chunks[first:]:
        yield tag, False


def literal_checker(text, *, snapshot=False, batch=False, scope="all"):
    """Resolve ambiguous punctuation once per draft, against the installed dictionaries."""
    keys = set()
    for line in text.splitlines():
        if not batch and "::" not in line:
            continue
        plain = ungroup(line, lambda m: m[2])
        for item in re.split("[,，]", plain):
            item = item.strip()
            if not item:
                continue
            subject, term = split_subject(item)
            # No guessing from capitalization or length for formal, punctuated names.
            if (term.endswith((".", "!", "?")) or re.search(r"\d\.\d+$", term)
                    or batch and ("::." in line or len(term.split()) > 8 or "::" in item
                                  or item[0] in "#|" or subject or PROSE_LEAD.match(item)
                                  or PREP_CLAUSE.match(item) or item[0].isupper())):
                keys.update((normalize(item), normalize(term)))
    known = set()
    if keys:
        rows, aliases = tags_exact(keys) if scope != "launcher" else ([], {})
        known.update(name for name, _, _ in rows if name in keys)
        known.update(key for key in aliases if not key.isalpha())
        if not snapshot and keys - known and (ASSETS / "launcher.sqlite3").is_file():
            known.update(hit.name for hit in launcher(scope, keys=keys - known))
    return lambda value: normalize(value) in known


def batch_words(content, issues_only=False, *, allow_prose=False, snapshot=False, scope="all", no_presets=False):
    """Read plain tags or a comma-separated draft. Never pass prose off as a hit."""
    # Windows pipes may supply CRLF while preset files are read with universal newlines.
    content = content.replace("\r\n", "\n").replace("\r", "\n")
    if "```" in content:
        content = pasted_fields(content, no_presets)
    unique = {}
    prose = []
    review = {}

    def flag(number, fragment):
        if issues_only:
            review[number] = review.get(number, 0) + 1
        else:
            print(f"REVIEW L{number}  {fragment}", file=sys.stderr)

    is_literal = literal_checker(content, snapshot=snapshot, batch=True, scope=scope)
    for number, line in enumerate(content.splitlines(), 1):
        line = line.strip()
        if line.startswith(("#", "|")) and not is_literal(line.split(",", 1)[0].split("，", 1)[0]):
            continue
        if not line or line.startswith(("```", "**", "建议尺寸 ", "UC 已")):
            continue
        line = re.sub(r"^@(?:material|detail)\s+", "", line, flags=re.I)
        line = re.sub(r"^Character\s+\d+\s*[:：]\s*", "", line, flags=re.I)
        if re.match(r"^text\s*:", line, re.I):
            print(f"TEXT L{number}  画内字另核", file=sys.stderr)
            continue
        # Some formal names contain literal double colons. Protect just those
        # exact comma fields; neighbouring unmatched weights still fail.
        line = normalize_commas(line)
        weighted = bool(re.match(r"-?\d+(?:\.\d+)?::", line))
        if "::" in line:
            marker = "\x00"
            if marker in line:
                raise ValueError("输入含空字符")
            parts = re.split(r"([,，])", line)
            line = "".join(p.replace("::", marker) if "::" in p and is_literal(p) else p for p in parts)
            try:
                check_weights(line, is_literal)
            except ValueError as exc:
                raise ValueError(f"第 {number} 行{exc}") from exc
            line = ungroup(line, lambda m: unwrap_weight(m, is_literal)).replace(marker, "::")
        for word, sentence in draft_fragments(line, is_literal):
            if sentence:
                prose.append(normalize(word))
                flag(number, word)
                continue
            # In a named action group, check both the subject and its first tag.
            subject, term = split_subject(word)
            if subject and not is_literal(word):
                word = term
                if not re.fullmatch(r"Character\s+\d+", subject, re.I):
                    unique.setdefault(normalize(subject), subject)
            repeated_phrase = (weighted and " " in word and normalize(word) not in unique
                               and any(normalize(word) in sentence for sentence in prose))
            known_title = is_literal(word)
            if not known_title and (repeated_phrase or len(word.split()) > 8
                                    or re.match(r"^Character\s+\d+\b", word, re.I)):
                flag(number, word)
                continue
            unique.setdefault(normalize(word), word)
    if review:
        locations = ",".join(f"L{line}" + (f"x{n}" if n > 1 else "") for line, n in review.items())
        print(f"REVIEW {locations}  短句另核", file=sys.stderr)
    if not unique and not (allow_prose and prose):
        raise ValueError("没有可查标签，短句和画内字需要另行核对")
    return unique.values()


def guide(requests):
    """Read selected local guide sections without opening tag databases."""
    root = ASSETS.parent / "references"
    available = {p.stem: p for p in root.glob("*.md") if p.is_file() and p.resolve().parent == root.resolve()}
    grouped = {}
    for request in requests:
        topic, _, key = request.partition("#")
        topic = topic.removesuffix(".md")
        if topic not in available:
            raise ValueError("可选资料 " + "、".join(sorted(available)))
        grouped.setdefault(topic, []).append(key)
    output = {}
    for topic, keys in grouped.items():
        text = available[topic].read_text(encoding="utf-8-sig")
        # Titles inside worked examples belong to that example, not to a separate section.
        headings = list(re.finditer(r'(?m)^(?:<a id="([^"]+)"></a>\n)?(?(1)#{2,3}|##) (?!《)([^\n]+)', text))
        if not headings:
            raise ValueError(f"{topic} 只有一节，请直接阅读 {topic}.md")
        titles = [(m[1] or "", m[2].strip()) for m in headings]
        menu = " | ".join(f"{k} {title}".strip() for k, title in titles)
        for key in keys:
            if not key:
                output[topic, -1] = f"{topic}  {menu}"
                continue
            found = [i for i, pair in enumerate(titles) if key in pair]
            if not found:
                found = [i for i, (_, title) in enumerate(titles) if title.startswith(key + " · ")]
            if not found:
                found = [i for i, (_, title) in enumerate(titles) if key in title]
            if len(found) != 1:
                raise ValueError(f"请指定 {topic} 唯一章节  {menu}")
            i = found[0]
            end = headings[i+1].start() if i+1 < len(headings) else len(text)
            output[topic, i] = text[headings[i].start():end].strip()
    print("\n\n".join(output.values()))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    add_scopes(parser)
    sub = parser.add_subparsers(dest="command", required=True)
    sections = sub.add_parser("guide", help="读指定参考章节，如 guide library#finish fields#uc。省略 #章节只列目录")
    sections.add_argument("terms", nargs="+")
    add = sub.add_parser("import-samples", allow_abbrev=False, help="显式导入个人素材，支持 JSON、JSONL 或带 --id 的纯文本")
    add.add_argument("source", help="文件路径，或 - 从标准输入读取")
    add.add_argument("--id", help="以纯文本导入单条正文，指定编号")
    add.add_argument("--title", help="纯文本素材标题")
    add.add_argument("--replace", action="store_true", help="允许完整替换同编号素材")
    for cmd in ("exact", "batch", "search", "zh", "show", "find"):
        p = sub.add_parser(cmd)
        p.add_argument("terms", nargs=1 if cmd == "batch" else "*" if cmd == "find" else "+")
        if cmd in ("exact", "batch", "search", "zh"):
            add_scopes(p)
        if cmd == "batch":
            p.add_argument("--no-presets", action="store_true", help="核对成稿时不读取个人配置")
            p.add_argument("--compact", action="store_true", help="合并展示常见通用词，其余保留明细")
            p.add_argument("--issues-only", action="store_true", help="常用词只计数，短句只列位置，保留专名、来源及疑点")
            p.add_argument("--warn-missing", action="store_true", help="供排版核词使用，缺词或只有关系句时提示复核")
            p.description = "核对多行标签。传 - 使用标准输入，也可传已有文件路径。"
        if cmd == "search":
            p.description = "同一词条或别名须包含全部关键词，按空格或下划线拆分，顺序不限。"
        if cmd in ("search", "zh", "find"):
            p.add_argument("-n", type=int, default=10)
        if cmd == "find":
            p.add_argument("--group", help="按自定义组名过滤")
            p.add_argument("--curated", action="store_true", help="只搜索 curated 为 true 的个人素材")
        if cmd == "show":
            p.add_argument("--base-only", action="store_true", help="只看素材正文")
            p.add_argument("--with-uc", action="store_true", help="单独展开历史 UC")
            p.add_argument("--with-text", action="store_true", help="单独展开历史画内字")
            p.add_argument("--with-style", action="store_true", help="显示另存的历史画风与质量词")
    args = parser.parse_args()
    flags = [k for k in ("danbooru", "launcher", "v5") if getattr(args, k, False)]
    snapshot = getattr(args, "snapshot", False)
    if (flags or snapshot) and args.command not in ("exact", "batch", "search", "zh"):
        parser.error("查词范围只适用于 exact、batch、search、zh")
    if len(flags) > 1 or (snapshot and flags and flags[0] != "danbooru"):
        parser.error("查词范围互斥，--snapshot 仅可搭配 --danbooru")
    scope = flags[0] if flags else "all"
    if getattr(args, "n", 1) < 1:
        parser.error("-n 应为正数")
    try:
        if args.command in ("import-samples", "find", "show"):
            import samples
            return {"import-samples": samples.add, "find": samples.find, "show": samples.show}[args.command](args)
        if args.command == "guide":
            return guide(args.terms)
        if args.command == "exact":
            return exact(args.terms, scope, snapshot=snapshot)
        if args.command == "batch":
            content = (sys.stdin.buffer.read().decode("utf-8-sig") if args.terms[0] == "-"
                       else Path(args.terms[0]).read_text(encoding="utf-8-sig"))
            words = batch_words(content, issues_only=args.issues_only,
                                allow_prose=args.warn_missing, snapshot=snapshot, scope=scope,
                                no_presets=args.no_presets)
            if not words:
                print("WARN 仅有待复核短句，没有已核标签。", file=sys.stderr)
                return 0
            # Soften only a completed lookup with misses, never an I/O, syntax or process error.
            status = exact(words, scope, compact=args.compact, snapshot=snapshot, issues_only=args.issues_only)
            if status == 1 and args.warn_missing:
                print("WARN 请复核 MISS 项。已保留原文，不计作命中。", file=sys.stderr)
                return 0
            return status
        if args.command == "search":
            return search(" ".join(args.terms), args.n, scope, snapshot)
        if args.command == "zh":
            return chinese(" ".join(args.terms), args.n, scope, snapshot)
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
