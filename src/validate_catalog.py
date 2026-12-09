# src/validate_catalog.py
import json, re
from pathlib import Path
from collections import Counter

REQUIRED = {"name", "description", "method", "path", "area", "parameters", "source_url", "verified_on"}
ALLOWED_METHODS = {"GET", "POST"}  # los POST de lectura se revisan a mano

tools = json.loads(Path("data/tools/collection-selected.json").read_text(encoding="utf-8"))
errors = []

for t in tools:
    missing = REQUIRED - t.keys()
    if missing:
        errors.append(f"{t.get('name', '?')}: faltan {sorted(missing)}")
        continue
    if t["method"] not in ALLOWED_METHODS:
        errors.append(f"{t['name']}: método no permitido {t['method']}")
    declared = {p["name"] for p in t["parameters"] if p["in"] == "path"}
    in_path = set(re.findall(r"{(\w+)}", t["path"]))
    if declared != in_path:
        errors.append(f"{t['name']}: parámetros de ruta {in_path} vs declarados {declared}")

dups = [n for n, c in Counter(t.get("name") for t in tools).items() if c > 1]
if dups:
    errors.append(f"Nombres duplicados: {dups}")

print(f"Operaciones: {len(tools)}")
print("Por área:", dict(Counter(t.get("area") for t in tools)))
print("Errores:" if errors else "Catálogo válido ✔")
for e in errors:
    print(" -", e)
