"""Render every built email against every fixture and write the results to preview/.

Usage:
  python tools/render.py                 all emails, all scenarios
  python tools/render.py refill-reminder one email
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build import build_all  # noqa: E402
from klaviyo_shim import FIXTURES, ROOT, MessageSkipped, render  # noqa: E402

PREVIEW = ROOT / "preview"


def scenarios(email: str) -> list[tuple[str, dict]]:
    return [(path.stem, json.loads(path.read_text())) for path in sorted((FIXTURES / email).glob("*.json"))]


def main(only: str | None = None) -> None:
    built = build_all()
    manifest = json.loads((ROOT / "dist" / "manifest.json").read_text())
    gallery = {}
    for email, template in built.items():
        if only and email != only:
            continue
        out = PREVIEW / email
        out.mkdir(parents=True, exist_ok=True)
        gallery[email] = {**manifest[email], "scenarios": []}
        for name, fixture in scenarios(email):
            entry = {
                "id": name,
                "about": fixture.get("_about", ""),
                "data": {key: fixture[key] for key in ("person", "event") if key in fixture},
            }
            try:
                (out / f"{name}.html").write_text(render(template, fixture))
                print(f"ok       {email} / {name}")
            except MessageSkipped as skipped:
                entry["skipped"] = str(skipped)
                print(f"skipped  {email} / {name}  ({skipped})")
            gallery[email]["scenarios"].append(entry)
    if not only:
        # A script rather than JSON so index.html also works opened straight from disk.
        (PREVIEW / "data.js").write_text("window.PREVIEWS = " + json.dumps(gallery, indent=2) + ";\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
