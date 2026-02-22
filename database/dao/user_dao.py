from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from settings import async_session_maker
from .base_dao import BaseDao
from ..models import UserModel


class UserDao(BaseDao[UserModel]):
    model = UserModel

    @classmethod
    async def load_with_apples(cls, **filters) -> Optional[UserModel]:
        """
        Загружает модель пользователя вместе с его яблоками.
        :param filters: Фильтры, по которым ищем пользователя.
        :return: Объект модели UserModel или None, если не найден.
        """
        async with async_session_maker() as session:
            query = (
                select(cls.model)
                .options(selectinload(cls.model.apples))
                .filter_by(**filters)
            )
            result = await session.execute(query)
            return result.scalar_one_or_none()

    @classmethod
    async def reload_with_apples(cls, user: UserModel) -> UserModel:
        """
        Перезагружает модель пользователя вместе с его яблоками.
        :param user: UserModel объект, который перезагружаем
        :return: Обратно объект UserModel
        """
        async with async_session_maker() as session:
            await session.refresh(user, attribute_names=['apples'])
            return user
