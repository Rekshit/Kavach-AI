"""Kavach AI: collect -> transcribe -> analyse -> publish.  python run.py [--feed-only]"""
import csv, json, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "Data/1. Raw/YouTube/youtube_transcripts.csv"
NEWS = ROOT / "Data/2. Processed/YouTube/DailyNews"
PENDING = NEWS / "pending.json"
csv.field_size_limit(10**9)


def transcripts():
    with open(RAW, encoding="utf-8-sig", newline="") as f:
        return {r["video_id"]: r["published_at"][:10] for r in csv.DictReader(f)}


def step(script):
    print(f"\n=== {script} ===", flush=True)
    return subprocess.run([sys.executable, str(ROOT / script)], cwd=ROOT).returncode == 0


def pipeline():
    before = set(transcripts())
    step("Src/Collectors/youtube_metadata.py")
    step("Src/Collectors/youtube_transcripts.py")
    pending = set(json.loads(PENDING.read_text())) if PENDING.exists() else set()
    pending |= {d for v, d in transcripts().items() if v not in before}
    PENDING.write_text(json.dumps(sorted(pending)))
    # A date with new videos must be re-analysed; keep the old file in case Gemini fails.
    for d in pending:
        final = NEWS / "Final" / f"{d}.json"
        if final.exists():
            shutil.move(final, final.with_suffix(".bak"))
            shutil.rmtree(NEWS / "Batches" / d, ignore_errors=True)
    step("Src/AiAnalyzer/batch_processor.py")
    for d in list(pending):
        final = NEWS / "Final" / f"{d}.json"
        bak = final.with_suffix(".bak")
        if final.exists():
            bak.unlink(missing_ok=True)
            pending.discard(d)
        elif bak.exists():
            bak.rename(final)
    PENDING.write_text(json.dumps(sorted(pending)))


def build_feed():
    events = []
    for f in sorted((NEWS / "Final").glob("*.json"), reverse=True):
        for e in json.loads(f.read_text(encoding="utf-8"))["events"]:
            events.append({
                "d": e.get("publication_date") or f.stem,
                "h": e.get("headline", ""),
                "s": e.get("summary", ""),
                "c": e.get("category") or "Other",
                "l": e.get("location") or "",
                "src": sorted(set(e.get("source_creators") or [])),
                "u": [u for u in e.get("source_urls") or [] if u.startswith("https://www.youtube.com/")],
            })
    (ROOT / "web/data.js").write_text("window.FEED=" + json.dumps(events, ensure_ascii=False), encoding="utf-8")
    print(f"Published {len(events)} events to web/data.js")


if __name__ == "__main__":
    if "--feed-only" not in sys.argv:
        pipeline()
    build_feed()
