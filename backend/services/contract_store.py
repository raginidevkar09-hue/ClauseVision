import json
import os
from typing import Any, Dict, List, Optional

STORE_PATH = os.path.normpath(
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "data", "analysis_store.json")
)


def _ensure_store_dir() -> None:
    os.makedirs(os.path.dirname(STORE_PATH), exist_ok=True)


def _load_store() -> List[Dict[str, Any]]:
    _ensure_store_dir()
    if not os.path.exists(STORE_PATH):
        return []

    try:
        with open(STORE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _save_store(data: List[Dict[str, Any]]) -> None:
    _ensure_store_dir()
    with open(STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def list_contracts() -> List[Dict[str, Any]]:
    return [item["contract"] for item in _load_store() if "contract" in item]


def get_analysis(contract_id: str) -> Optional[Dict[str, Any]]:
    for item in _load_store():
        if item.get("contract", {}).get("id") == contract_id:
            return item
    return None


def save_analysis(analysis: Dict[str, Any]) -> Dict[str, Any]:
    store = _load_store()
    existing = next((item for item in store if item.get("contract", {}).get("id") == analysis["contract"]["id"]), None)
    if existing:
        store = [item if item.get("contract", {}).get("id") != analysis["contract"]["id"] else analysis for item in store]
    else:
        store.append(analysis)
    _save_store(store)
    return analysis


def delete_analysis(contract_id: str) -> bool:
    store = _load_store()
    filtered = [item for item in store if item.get("contract", {}).get("id") != contract_id]
    if len(filtered) == len(store):
        return False
    _save_store(filtered)
    return True
