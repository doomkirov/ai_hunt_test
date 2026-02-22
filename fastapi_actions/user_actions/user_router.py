from typing import Optional

from fastapi import APIRouter, Response, Request, Depends, Query

from database.models import UserModel
from .actions_class import UserActions
from .schemas import (
    UserRegisterSchema,
    UserLoginSchema,
    UserUpdateSchema,
    ChangeUserRoleSchema,
    ChangeActionRoleSchema,
)

user_router = APIRouter(
    prefix='/user',
    tags=['Операции пользователя'],
)


@user_router.post(
    '/register',
    summary='Зарегистрировать пользователя',
    description='Добавляет пользователя с указанными данными в БД, если такой email (логин) не занят',
)
async def register(user: UserRegisterSchema, response: Response):
    """
    Регистрируем пользователя в системе, если такого ещё не существует.
    :param user: Pydantic схема с данными о пользователе
    :param response: класс Response Fastapi
    :return:
    """
    return await UserActions.register(user, response=response)


@user_router.post(
    '/login',
    summary='Войти в аккаунт',
    description='Осуществляет вход в аккаунт пользователя по переданным email и password',
)
async def login(user: UserLoginSchema, response: Response):
    """
    Согласно переданным email и password выдаём пользователю cookie для авторизации по другим эндпоинтам.
    :param user: Pydantic схема с данными о пользователе
    :param response: класс Response Fastapi
    :return:
    """
    return await UserActions.login(user, response=response)


@user_router.get(
    '/logout',
    summary='Выйти из аккаунта',
    description='Осуществялет выход из аккаунта, если до этого пользователь был аутентифицирован',
)
async def logout(request: Request, response: Response):
    """
    Удаляем куки сервиса у пользователя для логаута.
    :param request: Объект Request Fastapi
    :param response: Объект Response Fastapi
    :return:
    """
    return await UserActions.logout(request, response)


@user_router.delete(
    '/delete',
    summary='Удалить свой/чужой аккаунт',
    description='Если в качестве query-параметра передан email - выполним проверку на уровень доступа пользователя. '
    'Если ничего не передано - удаляем того, кто сделал запрос.',
)
async def delete(
    response: Response,
    request_email: Optional[str] = Query(
        None, description='Email пользователя, которого нужно удалить'
    ),
    user: UserModel = Depends(UserActions.get_current_user),
):
    """
    Удалить пользователя. Если request_email не передан - удаляем user, иначе выполняется проверка на
    наличие прав доступа, затем user удалит аккаунт с email == request_email
    :param response: Объект Response Fastapi
    :param request_email: email пользователя, которого нужно удалить.
    :param user: Объект UserModel - пользователь, который делает запрос.
    :return:
    """
    return await UserActions.delete_user(
        response=response, request_email=request_email, requester_user=user
    )


@user_router.patch(
    '/update',
    summary='Обновить данные о себе',
    description='Если поле передано - оно будет заменено в БД, остальные останутся без изменений',
)
async def update(
    new_data: UserUpdateSchema, user: UserModel = Depends(UserActions.get_current_user)
):
    """
    Обновить информацию о себе.
    :param new_data: Новые данные о пользователе в формате pydantic schema UserUpdateSchema.
    :param user: Объект UserModel - пользователь, который делает запрос.
    :return:
    """
    return await UserActions.update_user(user=user, new_data=new_data)


@user_router.post(
    '/change_role',
    summary='Изменить роль пользователя',
    description='Изменяет роль пользователя с переданным email, если у запрашивающего есть такое право',
)
async def change_user_role(
    data: ChangeUserRoleSchema,
    user: UserModel = Depends(UserActions.get_current_user),
):
    """

    :param data: Данные об изменяемом пользователе.
    :param user: Объект UserModel - пользователь, который делает запрос.
    :return:
    """
    return await UserActions.change_user_role(data=data, requester_user=user)


@user_router.post(
    '/change_action_role',
    summary='Изменить роль для выполнения действия',
    description='Изменяет минимальное требование по роли у действия, если запрашивающий пользователь роли admin и выше',
)
async def change_action_role(
    data: ChangeActionRoleSchema,
    user: UserModel = Depends(UserActions.get_current_user),
):
    """
    Изменить минимально необходимую роль для выполнения действия.
    :param data: Данные об изменяемом действии.
    :param user: Объект UserModel - пользователь, который делает запрос.
    :return:
    """
    return await UserActions.change_action_role(data=data, requester_user=user)

@user_router.get(
    '/all',
    summary='Данные о всех пользователях',
    description='Возвращает словарём данные о каждом пользователе в БД - имя, фамилия, почта, is_active, роль.'
)
async def get_all_users_data(
    user: UserModel = Depends(UserActions.get_current_user),
):
    """
    Возвращает данные о всех пользователях, какие есть в БД
    :param user: Объект UserModel - пользователь, который делает запрос.
    :return:
    """
    return await UserActions.get_all_users_data(user=user)