"""User presets, v1. No disk writes on a read. Python 3.9+, standard library."""
import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

KEYS = ("quality", "style", "artist", "uc")
LEGACY = ("quality.txt", "style.txt", "artist.txt", "uc_default.txt")


def directory():
    custom = os.environ.get("NAI_V5_CONFIG_DIR")
    if not custom:
        return Path.home() / ".nai-v5-full"
    path = Path(custom).expanduser()
    if not path.is_absolute():
        raise ValueError("NAI_V5_CONFIG_DIR 请使用用户可写目录的绝对路径")
    return path


def blank():
    return dict.fromkeys(KEYS, "") | {"initialized": False}


def decode(payload):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError("JSON 中有重复字段")
            out[key] = value
        return out
    try:
        data = json.loads(payload, object_pairs_hook=pairs)
    except json.JSONDecodeError as exc:
        raise ValueError("预设需要 UTF-8 JSON 对象，请检查引号、反斜杠与换行") from exc
    if not isinstance(data, dict):
        raise ValueError("预设需要 JSON 对象")
    return data


def fields(data):
    data = dict(data)
    if "uc_default" in data:
        if "uc" in data:
            raise ValueError("uc 与 uc_default 只需传一个")
        data["uc"] = data.pop("uc_default")
    if not data or set(data) - set(KEYS):
        raise ValueError("请提供 quality、style、artist、uc 中的一项或多项")
    for key, value in data.items():
        if value is None:
            value = ""
        if not isinstance(value, str) or "\x00" in value:
            raise ValueError(f"预设字段 {key} 应为字符串或 null，不能含空字符")
        data[key] = value.replace("\r\n", "\n").replace("\r", "\n").strip()
    return data


def load(backup=False):
    file = directory() / ("presets.backup.json" if backup else "presets.json")
    try:
        raw = file.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        if backup:
            raise ValueError("尚无可恢复的预设备份")
        return blank()
    data = decode(raw)
    if set(data) != set(KEYS) | {"initialized"} or type(data["initialized"]) is not bool:
        raise ValueError("配置文件结构异常，请核对备份，或用 --no-presets 临时写稿")
    init = data.pop("initialized")
    return dict(fields(data), initialized=init)


def legacy(folder):
    root = Path(folder)
    if not root.is_dir():
        raise ValueError("请指定旧版的 assets 目录")
    data = {key: (root / file).read_text(encoding="utf-8-sig")
            for key, file in zip(KEYS, LEGACY) if (root / file).is_file()}
    if not any(value.strip() for value in data.values()):
        raise ValueError("旧目录中没有已填写的预设，保留当前配置")
    return fields({key: text for key, text in data.items() if text.strip()})


def _atomic(file, data):
    payload = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    temp = tempfile.NamedTemporaryFile(dir=file.parent, prefix=".nai-", delete=False)
    try:
        with temp:
            temp.write(payload)
            temp.flush()
            os.fsync(temp.fileno())
        os.replace(temp.name, file)
    finally:
        Path(temp.name).unlink(missing_ok=True)


@contextmanager
def _writer(root):
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    # OS locks are released when a client is interrupted, unlike a sentinel flag.
    with (root / ".write.lock").open("a+b") as fp:
        if os.name == "nt":
            import msvcrt
            fp.seek(0)
            msvcrt.locking(fp.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(fp.fileno(), fcntl.LOCK_EX)
        yield


def update(action, validate, patch=None):
    """Validate a complete snapshot before replacing anything. One previous nonempty profile."""
    root = directory()
    with _writer(root):
        if action == "restore":
            data = load(backup=True)
            # Leave the recovery copy intact even when the active file is damaged.
            previous = None
        else:
            previous = load()
            if action == "clear":
                data = blank()
            elif action == "skip":
                data = dict(previous, initialized=True)
            elif action == "save":
                data = dict(previous, **fields(patch), initialized=True)
            else:
                raise ValueError("未知配置操作")
        validate(data)
        if previous == data:
            return data
        if previous and action != "skip" and any(previous[key] for key in KEYS):
            _atomic(root / "presets.backup.json", previous)
        _atomic(root / "presets.json", data)
        return data
