from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from app.domain.interfaces import ITelegramUserRepo
from app.domain.model.TelegramUser import TelegramUser as DomainTelegramUser
from app.infrastructure.database.orm.telegram_user_orm import TelegramUser as ORMTelegramUser

class TelegramUserRepository(ITelegramUserRepo):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_or_update(self, user: DomainTelegramUser) -> DomainTelegramUser:
        # Try to find by chat_id
        q = select(ORMTelegramUser).where(ORMTelegramUser.chat_id == user.chat_id)
        res = await self.session.execute(q)
        orm_user = res.scalar_one_or_none()
        if orm_user:
            # update fields
            orm_user.user_name = user.user_name
            await self.session.commit()
            await self.session.refresh(orm_user)
            return DomainTelegramUser.model_validate(orm_user)
        # create
        orm = ORMTelegramUser(
            user_name=user.user_name,
            chat_id=user.chat_id,
        )
        self.session.add(orm)
        await self.session.commit()
        await self.session.refresh(orm)
        return DomainTelegramUser.model_validate(orm)

    async def get_by_chat_id(self, chat_id: int) -> Optional[DomainTelegramUser]:
        q = select(ORMTelegramUser).where(ORMTelegramUser.chat_id == chat_id)
        res = await self.session.execute(q)
        row = res.scalar_one_or_none()
        return DomainTelegramUser.model_validate(row) if row else None

    async def get_by_id(self, id: int) -> Optional[DomainTelegramUser]:
        q = select(ORMTelegramUser).where(ORMTelegramUser.id_user == id)
        res = await self.session.execute(q)
        row = res.scalar_one_or_none()
        return DomainTelegramUser.model_validate(row) if row else None
