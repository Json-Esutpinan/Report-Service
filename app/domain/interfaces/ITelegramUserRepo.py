from abc import ABC, abstractmethod
from typing import Optional
from app.domain.model.TelegramUser import TelegramUser

class ITelegramUserRepo(ABC):
    @abstractmethod
    async def create_or_update(self, user: TelegramUser) -> TelegramUser:pass

    @abstractmethod
    async def get_by_chat_id(self, chat_id: int) -> Optional[TelegramUser]:pass

    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[TelegramUser]:pass
