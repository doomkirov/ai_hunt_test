from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Query

from database.models import UserModel, AppleModel
from .actions_class import AppleActions

apple_router = APIRouter(
    prefix='/apple',
    tags=['Яблоки'],
)
CurrentUser = Annotated[UserModel, Depends(AppleActions.get_user_with_apples)]


@apple_router.get(
    '',
    summary='Получить все яблоки пользователя',
    description='Если пользователь аутентифицирован, то покажет все имеющиеся у него яблоки. '
    'Пользователь необходимого уровня может передать query-параметром email пользователя и '
    'узнать сколько у него яблок.',
)
async def get_apple_list(
    requester_user: CurrentUser,
    requested_email: Optional[str] = Query(
        None, description='Email пользователя, чьи яблоки хотим получить'
    ),
):
    return await AppleActions.get_apple_list(
        requester_user=requester_user,
        requested_email=requested_email,
    )


@apple_router.post(
    '/buy',
    summary='Добавить одно яблоко',
    description='Текущий залогиненный пользователь получает яблоко.',
)
async def buy_apple(
    requester_user: CurrentUser,
):
    return await AppleActions.buy_apple(requester_user=requester_user)
