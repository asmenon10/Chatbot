# schemas.py
from pydantic import BaseModel
from typing import List, Optional

class UserQuery(BaseModel):
    user_input: str
    history: List[str] = []
    session_id: str = "default"

class ActionButton(BaseModel):
    text: str
    action_id: str
    description: str

class BotResponse(BaseModel):
    reply: str
    action_buttons: Optional[List[ActionButton]] = None