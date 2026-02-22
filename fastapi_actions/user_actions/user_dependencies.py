import inspect
from datetime import datetime, UTC, timedelta
from typing import Optional, Sequence

from jose import jwt, JWTError
from fastapi import Request, Depends, Response
from passlib.context import CryptContext

from database.dao import UserDao
from database.models import UserModel
from settings import settings
from fastapi_actions import (
    UserNotAuthorizedException,
    UserNotFoundException,
    NotEnoughPermissionsException,
    get_action_role_object,
)

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
cookie_expire_in: int = 60


def hash_password(password: str) -> str:
    """
    Функция приведения пароля к его захэшированной версии.
    :param password: Пароль пользователя.
    :return: Хэш.
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Функция сверки пароля с хэшем - при совпадении -> True, инчае False
    :param plain_password: Пароль в незашифрованном виде.
    :param hashed_password: Хэш пароля.
    :return: Булево значение в зависимости от результата проверки. True == Success.
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict) -> str:
    """
    Создаёт для пользователя access_token.
    :param data: Данные о пользователе в виде словаря.
    :return: Захэшированный
    """
    to_encode = data.copy()
    expire = datetime.now(UTC) + timedelta(minutes=cookie_expire_in)
    to_encode.update({'exp': expire})
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    return encoded_jwt


def get_token(request: Request) -> str:
    """
    Получить из объекта запроса Request Fastapi куки.
    :param request: объект Request Fastapi
    :return: Куки (токен) пользователя, который сделал запрос.
    """
    token = request.cookies.get(settings.JWT_COOKIE_NAME)
    if not token:
        raise UserNotAuthorizedException
    return token


def decode_token(token: str = Depends(get_token)) -> dict:
    """
    Декодировать токен JWT для получения из него данных.
    :param token: Куки (токен) пользователя, который сделал запрос.
    :return: Словарь с данными, полученными из токена.
    """
    try:
        decoded = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        return decoded
    except JWTError:
        raise UserNotAuthorizedException


def verify_token_not_expired(response: Response, token_data: dict = Depends(decode_token)) -> int:
    """
    Убеждаемся, что токен всё ещё действителен и его срок жизни не истёк.
    :param response: Объект Response Fastapi.
    :param token_data: Словарь с данными, полученными из токена.
    :return: Id пользователя, полученный из данных токена.
    """
    expire = token_data.get('exp')
    if not expire:
        response.delete_cookie(settings.JWT_COOKIE_NAME)
        raise UserNotAuthorizedException

    if expire < datetime.now(UTC).timestamp():
        response.delete_cookie(settings.JWT_COOKIE_NAME)
        raise UserNotAuthorizedException

    user_id = token_data.get('sub')
    if not user_id:
        raise UserNotAuthorizedException

    try:
        user_id = int(user_id)
    except ValueError:
        raise UserNotAuthorizedException

    return user_id


async def non_self_deletion(
    request_email: str, requester_user: UserModel
) -> dict[str, str]:
    """
    Удаление одним пользователем другого, если у удаляющего роль выше, чем у удаляемого.
    :param request_email: Email удаляемого пользователя.
    :param requester_user: UserModel объект удаляющего пользователя.
    :return: Словарь со статусом.
    """
    action_role = await get_action_role_object(
        func_name=inspect.currentframe().f_code.co_name
    )
    if requester_user.role > action_role.required_role:
        user_to_delete: Optional[UserModel] = await UserDao.find_one_or_none(
            email=request_email
        )
        if not user_to_delete:
            raise UserNotFoundException

        if not requester_user.role > user_to_delete.role:
            raise NotEnoughPermissionsException

        user_to_delete.is_active = False
        user_to_delete = await UserDao.update_obj(user_to_delete)
    else:
        raise NotEnoughPermissionsException
    return {'status': 'success', 'deleted_user_email': user_to_delete.email}

def serialize_users_data(
    users: Sequence[UserModel]
) -> list[dict]:
    """
    Преобразовывает данные о пользователях в словарь.
    :param users: Список объектов UserModel для сериализации.
    :return: Список словарей с данными.
    """
    if not users:
        return []
    result = []
    for user in users:
        result.append({
            'id': user.id,
            'name': user.name,
            'lastname': user.lastname,
            'email': user.email,
            'is_active': user.is_active,
            'role': user.role.name,
        })
    return result
