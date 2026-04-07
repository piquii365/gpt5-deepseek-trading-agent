import json, os
from datetime import datetime, timezone


STORE_PATH = 'strategy_store.json'


def load_strategies() -> list[dict]:
    if not os.path.exists(STORE_PATH):
        return []
    if os.path.getsize(STORE_PATH) == 0:
        return []
    with open(STORE_PATH) as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            return []
    return data if isinstance(data, list) else []


def save_strategies(strategies: list[dict]):
    with open(STORE_PATH, 'w') as f:
        json.dump(strategies, f, indent=2)


def add_or_update(name: str, rules: str, confidence: float, source: str):
    store = load_strategies()
    for s in store:
        if s['name'] == name:
            s['rules']      = rules
            s['confidence'] = confidence
            s['version']   += 1
            s['updated_at'] = datetime.now(timezone.utc).isoformat()
            save_strategies(store)
            return
    store.append({'name': name, 'rules': rules, 'confidence': confidence,
                  'source': source, 'version': 1,
                  'created_at': datetime.now(timezone.utc).isoformat(),
                  'updated_at': datetime.now(timezone.utc).isoformat()})
    save_strategies(store)
