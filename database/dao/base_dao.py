from typing import TypeVar, Optional, Type, Union, Generic, Sequence

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from logger import logger
from settings import AlchemyBaseModel, async_session_maker

T = TypeVar('T', bound=AlchemyBaseModel)


class BaseDao(Generic[T]):
    model: Optional[Type[T]] = None

    @classmethod
    async def create_obj(cls, obj: T) -> Union[str, T]:
        """
        Сохраняем переданный объект модели в БД.
        :param obj: Объект cls.model.
        :return:
        """
        async with async_session_maker() as session:
            try:
                session.add(obj)
                await session.commit()
                await session.refresh(obj)
                return obj
            except IntegrityError:
                await session.rollback()
                return 'already_existed'
            except Exception as e:
                logger.error(
                    f'Ошибка при создании экземпляра модели {cls.model}: {e}',
                    exc_info=True,
                )
                await session.rollback()
                return f'Unable to create object {type(obj).__name__}: {obj}'

    @classmethod
    async def update_obj(cls, obj: T) -> T:
        """
        Обновление экземпляра модели, подразумевающее загрузку всех внесённых программно изменений в БД.
        Если экземпляр модели отсутствует в бд - будет создан новый.
        :param obj: Объект модели, изменения которого нужно зафиксировать в бд.
        :return: Возвращает обратно обновленный объект модели.
        """
        async with async_session_maker() as session:
            try:
                merged_obj = await session.merge(obj)
                await session.commit()
                await session.refresh(merged_obj)

                return merged_obj

            except IntegrityError:
                await session.rollback()

    @classmethod
    async def find_one_or_none(cls, **filter_by) -> Optional[T]:
        """
        Найти объект в БД согласно переданным фильтрам.
        :param filter_by: Фильтры (колонка - значение), по которым ищем объект
        :return: Один объект или ничего.
        """
        async with async_session_maker() as session:
            query = select(cls.model).filter_by(**filter_by)
            result = await session.execute(query)
            return result.scalar_one_or_none()

    @classmethod
    async def bulk_insert(cls, objects: Sequence[T]) -> None:
        """
        Вставляет в БД все переданные объекты.
        :param objects: Последовательность объектов.
        :return:
        """
        async with async_session_maker() as session:
            session.add_all(objects)
            await session.commit()


    @classmethod
    async def get_all_attr_as_str(cls, attr: str) -> Sequence[str]:
        """
        Получаем все значения по одной колонке модели attr.
        :param attr: Атрибут модели, значения которого нужно получить.
        :return: Итерируемый объект со строками всех найденных значений.
        """
        async with async_session_maker() as session:
            query = select(getattr(cls.model, attr))
            result = await session.execute(query)
            data = result.scalars().all()
            return data

    @classmethod
    async def get_all(cls) -> Sequence[T]:
        """
        Собираем в БД все записи по cls.model
        :return: Итерируемый объект с объектами cls.model.
        """
        async with async_session_maker() as session:
            query = select(cls.model)
            result = await session.execute(query)
            return result.scalars().all()
