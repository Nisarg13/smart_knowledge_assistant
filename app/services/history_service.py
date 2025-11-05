from collections import defaultdict
from typing import List, Dict

_HISTORY: Dict[str, List[Dict]] = defaultdict(list)

def add_history(user_id: str, question: str, answer: str) -> None:
    _HISTORY[user_id].append({"q": question, "a": answer})

def get_history(user_id: str):
    return _HISTORY.get(user_id, [])

def get_all_history():
    out = []
    for uid, items in _HISTORY.items():
        for it in items:
            out.append({"user_id": uid, **it})
    return out
