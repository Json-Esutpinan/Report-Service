from pydantic import BaseModel
from typing import Optional

class TelegramUser(BaseModel):
    id_user: int
    user_name: Optional[str]
    chat_id: int
    
    model_config = {
        "from_attributes": True
    }