import inspect
from typing import Optional, Union

from fastapi import Depends, HTTPException, status

from database.dao import UserDao, AppleDao
from database.models import UserModel, AppleModel
from fastapi_actions import (
    UserNotFoundException,
    NotEnoughPermissionsException,
    AccountDeletedOrBlockedException,
    get_action_role_object,
)
from .apple_dependencies import serialize_apples_data
from ..user_actions import verify_token_not_expired


class AppleActions:
    """
    Класс для выполнения всей логики эндпоинтов роутера apple.
    """

    @classmethod
    async def get_apple_list(
        cls, requester_user: UserModel, requested_email: Optional[str]
    ) -> dict[str, Union[str, list]]:
        """
        Получение списка всех яблок пользователя: если передан requested_email и у requester_user role >= требуемой,
        то будет возвращён список всех яблок у пользователя с email==requested_email, иначе возвращает
        яблоки пользователя requester_user.
        :param requester_user: Объект UserModel пользователя, который делает запрос.
        :param requested_email: Необязательный query-параметр с email пользователя, по которому нужно сделать сбор.
        :return: Словарь со статусом выполнения и собранными данными.
        """
        if requested_email:
            action_role = await get_action_role_object(
                func_name=inspect.currentframe().f_code.co_name
            )
            if not requester_user.role >= action_role.required_role:
                raise NotEnoughPermissionsException

            user = await UserDao.load_with_apples(email=requested_email)
            if not user:
                raise UserNotFoundException
        else:
            user = requester_user
        result = serialize_apples_data(user.apples)
        return {'status': 'success', 'data': result}

    @classmethod
    async def buy_apple(cls, requester_user: UserModel):
        """
        Пользователь, который делает запрос, получает яблоко
        :param requester_user: Объект UserModel - пользователь, делающий запрос.
        :return: Словарь со статусом выполнения задачи.
        """
        apple = AppleModel(
            user_id=requester_user.id,
        )
        result = await AppleDao.create_obj(apple)
        if type(result) == str:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result,
            )
        apple_data = serialize_apples_data([result])
        return {'status': 'success', 'data': apple_data}

    @classmethod
    async def get_user_with_apples(
        cls, user_id: str = Depends(verify_token_not_expired)
    ) -> UserModel:
        """
        Получаем пользователя по user_id, вытащенного с помощью зависимостей из cookies.
        Пользователь загружается сразу с подгруженными яблоками (user.apples).
        :param user_id: Id пользователя, который удалось получить из cookies.
        :return: Возвращает пользователя, которого нашли (UserModel).
        """
        user: UserModel = await UserDao.load_with_apples(id=user_id)
        if not user:
            raise UserNotFoundException
        if not user.is_active:
            raise AccountDeletedOrBlockedException
        return user
