from enum import IntEnum

from sqlalchemy import Integer, String, Enum
from sqlalchemy.orm import mapped_column, Mapped

from settings import AlchemyBaseModel


class UserRole(IntEnum):
    basic = 1
    moderator = 2
    admin = 3

    @classmethod
    def names(cls):
        return list(cls.__members__.keys())


class ActionRoleModel(AlchemyBaseModel):
    __tablename__ = 'action_role'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    action: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    required_role: Mapped[UserRole] = mapped_column(
        Enum(UserRole),
        nullable=False,
        default=UserRole.moderator,
    )
