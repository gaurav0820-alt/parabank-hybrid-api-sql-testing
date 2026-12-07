"""Rebuilds docs/charts/*.png from the current test suite (nothing is executed).

    python tools/generate_charts.py
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
os.chdir(ROOT)

from chart_style import hbar  # noqa: E402
from collect_inventory import collect  # noqa: E402

items = collect()
out = ROOT / "docs" / "charts"
out.mkdir(parents=True, exist_ok=True)

layer_names = {"ui": "UI (Selenium)", "api": "API (Requests)", "e2e": "Hybrid UI + API"}
by_layer = Counter(layer_names[m] for i in items for m in i["markers"] if m in layer_names)
hbar(out / "tests_by_layer.png", list(by_layer), list(by_layer.values()),
     "Tests by layer", f"{len(items)} PyTest test cases across UI, API and hybrid checks")

areas = [("register", "Registration"), ("login", "Login / logout"), ("logout", "Login / logout"),
         ("transfer", "Transfers"), ("bill", "Bill pay"), ("loan", "Loans"),
         ("response_time", "API performance"), ("account", "Accounts & balances"),
         ("balances", "Accounts & balances"), ("customer", "Customer data")]


def area(nodeid: str) -> str:
    name = nodeid.split("::")[-1].split("[")[0].lower()
    return next((label for key, label in areas if key in name), "Other")


by_area = Counter(area(i["nodeid"]) for i in items)
hbar(out / "tests_by_area.png", list(by_area), list(by_area.values()),
     "Tests by banking feature", "Same feature is often checked in more than one layer")

json.dump({"total": len(items), "by_layer": by_layer, "by_area": by_area},
          open(out / "inventory.json", "w"), indent=2)
print(f"{len(items)} tests -> charts written to {out}")
