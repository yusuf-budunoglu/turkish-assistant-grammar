"""Write grammars/lexicon.jsgf from tagrammar/lexicon.py."""
from pathlib import Path

from tagrammar.lexicon import build

ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    out = ROOT / "grammars" / "lexicon.jsgf"
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}")
