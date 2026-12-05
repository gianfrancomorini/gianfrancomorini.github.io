"""Refresh assets/slop-tv-ids.json with every video ID in the Slop TV playlist.

Runs on every site build and once a week, from .github/workflows/deploy.yml.
If YouTube can't be reached, the list already saved in the repo is kept.
"""
import datetime, json, pathlib, subprocess, sys

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "slop-tv-ids.json"
data = json.loads(OUT.read_text())
url = "https://www.youtube.com/playlist?list=" + data["playlist"]
try:
    res = subprocess.run(["yt-dlp", "--flat-playlist", "--print", "id", url],
                         capture_output=True, text=True, timeout=300)
    ids = [l.strip() for l in res.stdout.splitlines() if len(l.strip()) == 11]
except Exception as e:  # noqa: BLE001
    print("slop-tv: could not refresh list:", e)
    sys.exit(0)
if len(ids) < 50:
    print(f"slop-tv: only got {len(ids)} ids, keeping the saved list ({data['count']})")
    sys.exit(0)
data.update(ids=ids, count=len(ids), updated=datetime.date.today().isoformat())
OUT.write_text(json.dumps(data, separators=(",", ":")))
print(f"slop-tv: {len(ids)} videos")
