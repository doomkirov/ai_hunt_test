import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Integer, UUID, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from settings import AlchemyBaseModel

if TYPE_CHECKING:
    from .user_model import UserModel


class AppleModel(AlchemyBaseModel):
    __tablename__ = 'apples'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    data: Mapped[uuid.UUID] = mapped_column(
        UUID, autoincrement=True, default=uuid.uuid4, unique=True
    )

    user_id: Mapped[id] = mapped_column(Integer, ForeignKey('users.id'), nullable=False)
    user: Mapped['UserModel'] = relationship(
        'UserModel',
        back_populates='apples',
        uselist=False,
    )
