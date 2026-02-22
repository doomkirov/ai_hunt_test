from database.dao import BaseDao
from database.models import ActionRoleModel


class ActionRoleDao(BaseDao[ActionRoleModel]):
    model = ActionRoleModel
