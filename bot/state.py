from typing import Optional

_user_states: dict[int, dict] = {}

def get_state(user_id: int) -> Optional[dict]:
    return _user_states.get(user_id)

def set_state(user_id: int, step: str, **data) -> None:
    _user_states[user_id] = {"step": step, "data": data}

def clear_state(user_id: int) -> None:
    _user_states.pop(user_id, None)