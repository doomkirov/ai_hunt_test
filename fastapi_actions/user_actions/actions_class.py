import inspect
from typing import Optional, Union

from fastapi import HTTPException, Response, Request, Depends
from starlette import status

from database.dao import UserDao, ActionRoleDao
from database.models import UserModel, UserRole
from settings import settings
from .schemas import (
    UserRegisterSchema,
    UserLoginSchema,
    UserUpdateSchema,
    ChangeUserRoleSchema,
    ChangeActionRoleSchema,
)
from fastapi_actions import (
    EmailIsTakenException,
    UserNotFoundException,
    AccountDeletedOrBlockedException,
    IncorrectPasswordException,
    get_action_role_object,
    NotEnoughPermissionsException,
    get_action_not_initialized_exception,
)
from .user_dependencies import (
    hash_password,
    verify_password,
    verify_token_not_expired,
    create_access_token,
    non_self_deletion, serialize_users_data,
)


class UserActions:
    @classmethod
    async def register(
        cls, user_data: UserRegisterSchema, response: Response
    ) -> dict[str, str]:
        """
        Выполняет создание экземпляпа UserModel и задаёт куки для последующей авторизации.
        :param user_data: Данные о пользователе согласно UserRegisterSchema Pydantic BaseModel.
        :param response: Объект Response Fastapi.
        :return: Словарь со статусом выполнения.
        """
        user: UserModel = await UserDao.find_one_or_none(email=user_data.email)
        if user:
            if user.is_active:
                raise EmailIsTakenException
            else:
                password_hash = hash_password(user_data.password)
                user.is_active = True
                user.password_hash = password_hash
                user.name = user_data.name
                user.lastname = user_data.lastname
                user = await UserDao.update_obj(user)
        else:
            password_hash = hash_password(user_data.password)
            user = UserModel(
                name=user_data.name,
                lastname=user_data.lastname,
                email=user_data.email,
                password_hash=password_hash,
            )
            user = await UserDao.create_obj(user)

        if type(user) == str:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=user)

        token = cls._set_access_token(user.id, response=response)
        return {'status': 'registered and logged id', 'token': token}

    @classmethod
    async def login(
        cls, user_data: UserLoginSchema, response: Response
    ) -> dict[str, str]:
        """
        Аутентификация пользователя с указанием в Response-объекте куки для последующей авторизации.
        :param user_data: Данные о пользователе согласно UserLoginSchema Pydantic BaseModel.
        :param response: Объект Response Fastapi.
        :return: Словарь со статусом выполнения.
        """
        user: UserModel = await UserDao.find_one_or_none(email=user_data.email)
        if not user or not user.is_active:
            raise UserNotFoundException
        if not verify_password(user_data.password, user.password_hash):
            raise UserNotFoundException

        token = cls._set_access_token(user_id=user.id, response=response)
        return {'status': 'logged_id', 'token': token}

    @classmethod
    async def logout(cls, request: Request, response: Response) -> dict[str, str]:
        """
        Осуществляет удаление куки для авторизации из Response-объекта Fastapi
        :param request: объект Request Fastapi
        :param response: объект Response Fastapi
        :return: Словарь со статусом
        """
        if not request.cookies.get(settings.JWT_COOKIE_NAME):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail='Not logged in'
            )
        response.delete_cookie(settings.JWT_COOKIE_NAME)
        return {'status': 'logged_out'}

    @classmethod
    async def get_current_user(
        cls, user_id: str = Depends(verify_token_not_expired)
    ) -> UserModel:
        """
        Получаем пользователя по user_id, вытащенного с помощью зависимостей из cookies.
        :param user_id: Id пользователя, который удалось получить из cookies.
        :return: Возвращает пользователя, которого нашли.
        """
        user: UserModel = await UserDao.find_one_or_none(id=user_id)
        if not user:
            raise UserNotFoundException
        if not user.is_active:
            raise AccountDeletedOrBlockedException
        return user

    @classmethod
    async def delete_user(
        cls, response: Response, request_email: Optional[str], requester_user: UserModel
    ) -> dict[str, str]:
        """
        Ставим флаг is_active в положение False у нужного пользователя. Если передан
        request_email - у этого пользователя, иначе - у requester_user с предварительной проверкой
        прав доступа.
        :param response: Объект Response Fastapi.
        :param request_email: Email пользователя, которого нужно удалить.
        :param requester_user: Пользователь, который делает запрос.
        :return:
        """
        if request_email:
            return await non_self_deletion(request_email, requester_user)
        else:
            requester_user.is_active = False
            requester_user = await UserDao.update_obj(requester_user)
            response.delete_cookie(settings.JWT_COOKIE_NAME)
            return {'status': 'success', 'deleted_user_email': requester_user.email}

    @staticmethod
    def _set_access_token(user_id: int, response: Response) -> str:
        """
        Задаёт access_token в Response объекте Fastapi
        :param user_id: Id пользователя
        :param response: Response объект Fastapi
        :return:
        """
        access_token = create_access_token(data={'sub': str(user_id)})
        response.set_cookie(
            key=settings.JWT_COOKIE_NAME, value=access_token, httponly=True
        )
        return access_token

    @classmethod
    async def update_user(
        cls, user: UserModel, new_data: UserUpdateSchema
    ) -> dict[str, Union[str, list]]:
        """
        Обновляем переданные в UserUpdateSchema поля у пользователя.
        :param user: UserModel пользователя, запрашивающего обновление.
        :param new_data: UserUpdateSchema объект с новыми данными о пользователе.
        :return:
        """
        data_dump = new_data.model_dump(exclude_none=True)
        updated_fields = list(data_dump.keys())

        if 'new_password' in data_dump.keys():
            old_password = data_dump.pop('old_password')
            if not verify_password(old_password, user.password_hash):
                raise IncorrectPasswordException
            password_hash = hash_password(data_dump.pop('new_password'))
            user.password_hash = password_hash

        for key, value in data_dump.items():
            setattr(user, key, value)
        await UserDao.update_obj(user)

        return {'status': 'success', 'updated_data': updated_fields}

    @classmethod
    async def change_user_role(
        cls, data: ChangeUserRoleSchema, requester_user: UserModel
    ) -> dict[str, str]:
        """
        Изменить роль пользователя, email которого передан в data (ChangeRoleSchema).
        :param data: Данные по pydantic schema ChangeUserRoleSchema.
        :param requester_user: Объект UserModel - пользователь, выполняющий запрос.
        :return: Словарь со статусом
        """
        action_role = await get_action_role_object(
            func_name=inspect.currentframe().f_code.co_name
        )
        if not requester_user.role >= action_role.required_role:
            raise NotEnoughPermissionsException

        if not requester_user.role >= data.new_role:
            raise NotEnoughPermissionsException

        user_to_update = await UserDao.find_one_or_none(email=data.email)
        if not user_to_update:
            raise UserNotFoundException

        user_to_update.role = data.new_role
        user_to_update = await UserDao.update_obj(user_to_update)
        return {'status': 'success', 'new_role': user_to_update.role.name}

    @classmethod
    async def change_action_role(
        cls, data: ChangeActionRoleSchema, requester_user: UserModel
    ) -> dict[str, str]:
        """
        Меняет минимально необходимую роль для выполнения определённого действия.
        :param data: Словарь с данными по схеме ChangeActionRoleSchema.
        Содержит информацию о action и его новом required_role.
        :param requester_user: Объект UserModel - пользователь, выполняющий запрос.
        :return: Словарь со статусом выполнения.
        """
        if not requester_user.role >= UserRole.admin:
            raise NotEnoughPermissionsException

        action_model = await ActionRoleDao.find_one_or_none(action=data.action)
        if not action_model:
            raise get_action_not_initialized_exception(func_name=data.action)

        action_model.required_role = data.new_role
        action_model = await ActionRoleDao.update_obj(action_model)
        return {
            'status': 'success',
            'action': action_model.action,
            'new_role': action_model.required_role.name,
        }

    @classmethod
    async def get_all_users_data(cls, user: UserModel):
        action_role = await get_action_role_object(func_name=inspect.currentframe().f_code.co_name)
        if not user.role >= action_role.required_role:
            raise NotEnoughPermissionsException
        all_users = await UserDao.get_all()
        return {'status': 'success', 'data': serialize_users_data(all_users)}
