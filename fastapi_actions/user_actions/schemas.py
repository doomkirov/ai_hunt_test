from typing import Optional, Self

from pydantic import BaseModel, Field, EmailStr, model_validator, field_validator

from database.models import UserRole
from logger import logger


class UserRegisterSchema(BaseModel):
    name: str = Field(..., examples=['Ваня'], description='Имя пользователя')
    lastname: Optional[str] = Field(
        None, examples=['Пупкин'], description='Фамилия пользователя'
    )
    email: EmailStr = Field(
        ...,
        examples=['example@email.com'],
        description='Электронная почта пользователя (используется как логин)',
    )
    password: str = Field(
        ...,
        examples=['<PASSWORD>'],
        description='Пароль пользователя. В БД хранится в зашифрованном виде',
    )


class UserLoginSchema(BaseModel):
    email: EmailStr = Field(
        ...,
        examples=['example@email.com'],
        description='Электронная почта пользователя (используется как логин)',
    )
    password: str = Field(
        ...,
        examples=['<PASSWORD>'],
        description='Пароль пользователя. В БД хранится в зашифрованном виде',
    )


class UserUpdateSchema(BaseModel):
    name: Optional[str] = Field(None, examples=['Ваня'], description='Имя пользователя')
    lastname: Optional[str] = Field(
        None, examples=['Пупкин'], description='Фамилия пользователя'
    )
    email: Optional[EmailStr] = Field(
        None,
        examples=['example@email.com'],
        description='Электронная почта пользователя (используется как логин)',
    )
    new_password: Optional[str] = Field(
        None,
        examples=['<PASSWORD>'],
        description='Новый пароль, которым необходимо заменить старый.',
    )
    old_password: Optional[str] = Field(
        None,
        examples=['<PASSWORD>'],
        description='Текущий пароль пользователя. Обязателен к передаче, если передаётся параметр new_password',
    )

    @model_validator(mode='after')
    def validate_password_change(self) -> Self:
        """
        Если передан new_password - убеждаемся, что old_password также передан.
        :return:
        """
        if self.new_password is not None and self.old_password is None:
            raise ValueError('old_password обязателен, если передан new_password')
        return self


class ChangeRoleBaseSchema(BaseModel):

    @field_validator('new_role', mode='before', check_fields=False)
    def parse_role(cls, value):
        if isinstance(value, str):
            try:
                logger.info(f'VALUE = {value}')
                return UserRole[value]
            except KeyError:
                raise ValueError('Invalid role name')
        logger.error(f'ERROR - {value}')
        return value


class ChangeUserRoleSchema(ChangeRoleBaseSchema):
    new_role: UserRole = Field(
        ...,
        description='Новая роль пользователя с email',
        examples=UserRole.names(),
    )
    email: EmailStr = Field(
        ...,
        examples=['example@email.com'],
        description='Электронная почта пользователя (используется как логин)',
    )


class ChangeActionRoleSchema(ChangeRoleBaseSchema):
    new_role: UserRole = Field(
        ...,
        description='Новая минимально необходимая роль для действия',
        examples=UserRole.names(),
    )
    action: str = Field(
        ...,
        description='Действие, для которого требуется сменить уровень прав доступа',
        examples=['change_user_role', 'non_self_deletion'],
    )
