import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"
WORK = Path(os.environ.get("BM_WORK", ROOT / "work"))
OUT = Path(os.environ.get("BM_OUT", ROOT / "out"))
CACHE = WORK / "cache"
THUMBS = WORK / "thumbs"
SHEETS = WORK / "sheets"
LIBRARY = WORK / "library.json"
TAGS = WORK / "tags.json"
PLAN = WORK / "plan.json"
HISTORY = WORK / "history.json"


def ensure():
    for d in (WORK, CACHE, THUMBS, SHEETS, OUT):
        d.mkdir(parents=True, exist_ok=True)


def load_json(p: Path, default):
    try:
        return json.loads(Path(p).read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save_json(p: Path, data):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1))
    tmp.replace(p)
