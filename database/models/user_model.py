from typing import TYPE_CHECKING

from sqlalchemy import String, Integer, Boolean, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .role_model import UserRole
from settings import AlchemyBaseModel

if TYPE_CHECKING:
    from .apple_model import AppleModel


class UserModel(AlchemyBaseModel):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String)
    lastname: Mapped[str | None] = mapped_column(String, nullable=True)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole),
        nullable=False,
        default=UserRole.basic,
    )

    apples: Mapped[list['AppleModel']] = relationship(
        'AppleModel',
        back_populates='user',
        cascade='all, delete-orphan',
        uselist=True,
    )
