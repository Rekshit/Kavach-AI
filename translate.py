"""Pre-translate the newest stories to Hindi for the site:  python translate.py"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "Src/AiAnalyzer"))
from gemini_client import generate

feed = json.loads((ROOT / "web/data.js").read_text(encoding="utf-8")[len("window.FEED="):])
feed.sort(key=lambda e: (e["d"], len(e["src"])), reverse=True)
items = [{"h": e["h"], "s": e["s"]} for e in feed[:30]]
reply = generate("Translate each h and s into simple Hindi. Keep names and facts unchanged. "
                 "Return only a JSON array in the same order with keys h and s.\n" + json.dumps(items))
out = json.loads(reply[reply.index("["):reply.rindex("]") + 1])
if len(out) != len(items):
    sys.exit("Gemini returned a different number of stories. Run again.")
hi = {a["h"]: b for a, b in zip(items, out)}
(ROOT / "web/hi.js").write_text("window.HI=" + json.dumps(hi, ensure_ascii=False), encoding="utf-8")
print(f"Translated {len(hi)} stories")
