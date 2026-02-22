from fastapi import FastAPI

from database.dao import ActionRoleDao, UserDao
from database.models import UserRole, ActionRoleModel, UserModel
from fastapi_actions.apple_actions import apple_router
from fastapi_actions.user_actions import hash_password, user_router


async def lifespan(app: FastAPI):
    """
    Функция для выполнения действий перед загрузкой самого Fastapi.
    Проверяет чтобы в БД обязательно были все actions из списка all_actions_list.
    Добавляет несколько пользователей в бд для тестов и отладки.
    :param app: Объект FastAPI.
    :return:
    """
    # ---- ensure all actions created ----
    actions_in_db = await ActionRoleDao.get_all_attr_as_str(attr='action')
    missing_actions = list(set(all_actions.keys()) - set(actions_in_db))
    created_actions = []
    for action in missing_actions:
        created_actions.append(
            ActionRoleModel(
                action=action,
                required_role=all_actions[action],
            )
        )
    await ActionRoleDao.bulk_insert(created_actions)
    # ---- ensure test users exist ----
    existed_users = await UserDao.get_all_attr_as_str(attr='email')
    users = []
    for name, email, password, role in default_users:
        if email in existed_users:
            continue
        users.append(
            UserModel(
                name=name,
                email=email,
                password_hash=hash_password(password),
                role=role,
            )
        )
    if users:
        await UserDao.bulk_insert(users)
    yield


app = FastAPI(lifespan=lifespan)
all_actions = {
    'change_user_role': UserRole.admin,
    'get_apple_list': UserRole.admin,
    'non_self_deletion': UserRole.moderator,
    'get_all_users_data': UserRole.admin,
}
default_users = [
    ['Ivan', 'doomnewera@gmail.com', '1qwerty', UserRole.basic],
    ['Jenya', 'mrtwister@info.gg', 'ytrewq1', UserRole.moderator],
    ['Dima', 'example@example.com', '1wqreyt', UserRole.admin],
]
app.include_router(user_router)
app.include_router(apple_router)
