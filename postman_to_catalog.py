# src/postman_to_catalog.py
import json, re, sys
from pathlib import Path
from collections import Counter

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else "data/tools/[Qualtrics REST API].postman_collection.json")
OUT_ALL = Path("data/tools/[Qualtrics REST API].postman_collection.json")

def walk(items, folder=()):
    """Recorre carpetas anidadas y devuelve (carpeta, item) por cada request."""
    for it in items:
        if "item" in it:
            yield from walk(it["item"], folder + (it["name"],))
        elif "request" in it:
            yield folder, it

def desc(d):
    return (d.get("content", "") if isinstance(d, dict) else d or "").strip()

def to_tool(folder, it):
    req = it["request"]
    url = req["url"] if isinstance(req["url"], dict) else {"raw": req["url"]}
    raw = url.get("raw", "")
    path = re.sub(r"^\{\{\w+\}\}", "", raw.split("?")[0])      # quita {{baseUrl}}
    path = re.sub(r"/:(\w+)", r"/{\1}", path)                    # :id -> {id}
    path = re.sub(r"\{\{(\w+)\}\}", r"{\1}", path)               # {{id}} -> {id}

    params = [{"name": n, "in": "path", "type": "string", "required": True,
               "description": ""} for n in re.findall(r"{(\w+)}", path)]
    for q in url.get("query", []) or []:
        params.append({"name": q.get("key"), "in": "query", "type": "string",
                       "required": False, "description": desc(q.get("description"))[:120]})

    return {
        "name": re.sub(r"\W+", "_", it["name"].strip().lower()).strip("_"),
        "description": desc(req.get("description"))[:160] or it["name"],
        "method": req.get("method", "GET").upper(),
        "path": path,
        "area": folder[0] if folder else "sin_carpeta",
        "parameters": params,
        "has_example_response": bool(it.get("response")),
        "source_url": "",          # completar al verificar en la web
        "verified_on": "",
    }

if __name__ == "__main__":
    col = json.loads(SRC.read_text(encoding="utf-8"))
    tools = [to_tool(f, it) for f, it in walk(col.get("item", []))]
    OUT_ALL.parent.mkdir(parents=True, exist_ok=True)
    OUT_ALL.write_text(json.dumps(tools, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Colección: {col.get('info', {}).get('name', '?')}")
    print(f"Operaciones totales: {len(tools)}")
    print("Por método:", dict(Counter(t['method'] for t in tools)))
    print("Por área (top 5):", dict(Counter(t['area'] for t in tools).most_common(5)))
    print(f"Con ejemplo de respuesta: {sum(t['has_example_response'] for t in tools)}")
