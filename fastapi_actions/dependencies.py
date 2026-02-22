from database.dao import ActionRoleDao
from database.models import ActionRoleModel
from fastapi_actions import get_action_not_initialized_exception


async def get_action_role_object(func_name: str) -> ActionRoleModel:
    """
    Для каждой функции, где требуется проверка на уровень допуска, подразумевается наличие в БД ActionRoleModel
    соответствующей записи с action == func_name и required_role == минимальной роли для выполнения действия.
    По имени функции ищет соответствующий объект в БД по модели ActionRoleModel.
    Если не найдено, то ошибка 500_internal_server_error.
    :param func_name: Имя функции, для которой проверяем уровень допуска.
    :return: Объект ActionRoleModel.
    """
    action_role: ActionRoleModel = await ActionRoleDao.find_one_or_none(
        action=func_name
    )
    if not action_role:
        raise get_action_not_initialized_exception(func_name=func_name)
    return action_role
