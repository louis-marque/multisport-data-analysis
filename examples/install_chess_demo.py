"""Install a small synthetic example without overwriting original course data."""
from pathlib import Path
from shutil import copyfile

root = Path(__file__).resolve().parents[1]
source = root / "examples" / "chess"
destination = root / "data" / "chess"
files = [destination / name for name in ("player.csv", "match.csv")]
if any(path.exists() for path in files):
    raise SystemExit("Chess data already exists. Nothing was overwritten.")
destination.mkdir(parents=True, exist_ok=True)
for path in files:
    copyfile(source / path.name, path)
print("Synthetic chess example installed. Run python main.py and select Chess.")
