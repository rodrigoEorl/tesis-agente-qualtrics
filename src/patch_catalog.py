# src/patch_catalog.py
import json
from pathlib import Path

SRC = Path("data/tools/collection-selected.json")
NEW = Path("data/tools/new_post_tools.json")
OUT = Path("data/tools/tools_selected_v2.json")

RENAME = {
    "this_returns_all_audit_event_types": "list_audit_event_types",
    "retrieves_the_status_of_an_export_job": "get_audit_export_status",
    "retrieves_a_download_for_an_export_job": "download_audit_export_file",
    "list_events": "list_audit_events",
    "list_directories_for_a_brand": "list_directories",
    "list_opted_out_contacts_in_mailing_list": "list_mailing_list_opted_out_contacts",
    "get_questions": "list_survey_questions",
    "retrieve_a_survey_response": "get_survey_response",
    "list_sms_distribution": "list_sms_distributions",
    "retrieve_tickets_for_account": "list_tickets",
    "retrieve_root_causes_for_a_ticket": "get_ticket_root_causes",
    "get_ticket_export_job_status": "get_ticket_export_status",
}
REMOVE = {
    "get_user_api_token", "get_an_update_embedded_data_job_s_progress",
    "list_library_blocks", "get_imported_data_project_schema", "get_export_progress",
}
HIDDEN = {"pageSize", "skipToken", "offset", "useNewPaginationScheme"}
TYPES = {"pageSize": "integer", "offset": "integer", "includeCount": "boolean",
         "allTickets": "boolean", "newFormat": "boolean"}

tools = json.loads(SRC.read_text(encoding="utf-8"))
if NEW.exists():
    tools += json.loads(NEW.read_text(encoding="utf-8"))

out, todo = [], []
for t in tools:
    if t["name"] in REMOVE:
        continue
    t["name"] = RENAME.get(t["name"], t["name"])
    t["description"] = " ".join(t["description"].split())
    t.pop("has_example_response", None)
    if not t.get("source_url") or not t.get("verified_on"):
        todo.append(f"{t['name']}: falta source_url o verified_on")
    elif t["source_url"].rstrip("/").endswith("developer-docs.qualtrics.com"):
        todo.append(f"{t['name']}: source_url genérica")
    names = {p["name"] for p in t["parameters"]}
    for p in t["parameters"]:
        p["type"] = TYPES.get(p["name"], p["type"])
        if p["name"] in HIDDEN:
            p["hidden"] = True
    if "skipToken" in names:
        t["pagination"] = {"style": "skipToken"}
    elif "offset" in names:
        t["pagination"] = {"style": "offset"}
    out.append(t)

OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Operaciones: {len(out)} (meta: 30)")
print("\n".join(todo) or "Sin pendientes")
