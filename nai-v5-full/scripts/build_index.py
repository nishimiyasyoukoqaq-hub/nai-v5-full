"""从 assets/tags.tsv.gz 构建高速离线 SQLite 索引（assets/tags_index.sqlite3）。"""
import gzip
import os
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
SOURCE = ASSETS / "tags.tsv.gz"
TARGET = ASSETS / "tags_index.sqlite3"


def build():
    if not SOURCE.is_file():
        raise FileNotFoundError(f"缺少词库源文件: {SOURCE}")
    fd, tmp_name = tempfile.mkstemp(prefix="tags_index_", suffix=".sqlite3", dir=ASSETS)
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        with closing(sqlite3.connect(tmp_path)) as db:
            db.execute("PRAGMA journal_mode=OFF")
            db.execute("PRAGMA synchronous=OFF")
            db.execute("PRAGMA temp_store=MEMORY")
            db.execute("CREATE TABLE tags(name TEXT PRIMARY KEY, category TEXT NOT NULL, posts INTEGER NOT NULL) WITHOUT ROWID")
            db.execute("CREATE TABLE aliases(alias TEXT NOT NULL, name TEXT NOT NULL)")
            tags_batch, alias_batch = [], []
            with gzip.open(SOURCE, "rt", encoding="utf-8") as f:
                for line in f:
                    name, category, posts, *other = line.rstrip("\n").split("\t")
                    tags_batch.append((name, category, int(posts)))
                    for a in other:
                        if a:
                            alias_batch.append((a, name))
                    if len(tags_batch) >= 20000:
                        db.executemany("INSERT OR REPLACE INTO tags VALUES (?,?,?)", tags_batch)
                        tags_batch.clear()
                    if len(alias_batch) >= 20000:
                        db.executemany("INSERT INTO aliases VALUES (?,?)", alias_batch)
                        alias_batch.clear()
            if tags_batch:
                db.executemany("INSERT OR REPLACE INTO tags VALUES (?,?,?)", tags_batch)
            if alias_batch:
                db.executemany("INSERT INTO aliases VALUES (?,?)", alias_batch)
            db.execute("CREATE INDEX idx_aliases_alias ON aliases(alias)")
            db.execute("CREATE INDEX idx_aliases_name ON aliases(name)")
            db.execute("PRAGMA user_version = 1")
            db.commit()
            db.execute("VACUUM")
        os.replace(tmp_path, TARGET)
        return TARGET
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise


if __name__ == "__main__":
    out = build()
    print(f"Built {out} ({out.stat().st_size:,} bytes)")
