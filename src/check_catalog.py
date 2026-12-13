# src/check_catalog.py
import json, sys
from pathlib import Path

cat = json.loads(Path("data/tools/tools_selected_v2.json").read_text(encoding="utf-8"))
names = [t["name"] for t in cat]
errs = []

if len(cat) != 30: errs.append(f"Hay {len(cat)} operaciones, se esperaban 30")
if len(set(names)) != len(names): errs.append("Nombres duplicados")

for t in cat:
    for k in ("name", "description", "method", "path", "area", "parameters", "source_url", "verified_on"):
        if not t.get(k) and k != "parameters":
            errs.append(f"{t['name']}: falta {k}")
    for p in t["parameters"]:
        if p["name"] in {"pageSize", "skipToken", "offset", "useNewPaginationScheme"} and not p.get("hidden"):
            errs.append(f"{t['name']}.{p['name']}: paginado visible")
        if p["name"] in {"pageSize", "offset"} and p["type"] != "integer":
            errs.append(f"{t['name']}.{p['name']}: tipo {p['type']}")
    if t["method"] == "POST" and t["name"] not in {"start_response_export", "start_audit_export", "start_ticket_export"}:
        errs.append(f"{t['name']}: POST no permitido")

# planes contra catálogo
plans = Path("data/train/base_plans.jsonl")
if plans.exists():
    for line in plans.read_text(encoding="utf-8").splitlines():
        if not line.strip(): continue
        e = json.loads(line)
        for n in e["candidates"] + [s["name"] for s in e["plan"]]:
            if n not in names:
                errs.append(f"{e['id']}: '{n}' no existe en el catálogo")

print("\n".join(errs) or "Catálogo y planes consistentes")
sys.exit(1 if errs else 0)
