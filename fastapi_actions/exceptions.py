from fastapi import HTTPException, status

EmailIsTakenException = HTTPException(
    status_code=status.HTTP_409_CONFLICT,
    detail='Адрес электронной почты уже занят',
)
UserNotFoundException = HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail='Пользователь с указанными данными не найден',
)
UserNotAuthorizedException = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail='Нет прав доступа к данному экндпоинту',
)
NotEnoughPermissionsException = HTTPException(
    status_code=status.HTTP_403_FORBIDDEN,
    detail='Недостаточно прав для выполнения действия',
)
AccountDeletedOrBlockedException = HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail='Учётная запись удалена или заблокирована',
)
IncorrectPasswordException = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail='Указан неверный пароль пользователя',
)


def get_action_not_initialized_exception(func_name: str) -> HTTPException:
    """
    Возвращает HTTPException со статусом 500 и сообщением, содержащим переданный func_name где возникла данная ошибка.
    :param func_name: Имя функции, в которой возникла ошибка.
    :return: Объект HTTPException для вызова исключения.
    """
    message = f'Для функции (метода) {func_name} не задан ActionRoleModel'
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER,
        detail=message,
    )
