from .base_dao import BaseDao
from ..models import AppleModel


class AppleDao(BaseDao[AppleModel]):
    model = AppleModel
