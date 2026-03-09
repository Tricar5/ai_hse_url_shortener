import logging
from typing import (
    Any,
    Generic,
    Optional,
    Type,
    TypeVar,
)

from pydantic import (
    BaseModel,
    ValidationError,
)
from sqlalchemy import (
    Select,
    select,
)

from shortener.db.connections.postgres import Postgres
from shortener.db.models.base import Base


ModelType = TypeVar('ModelType', bound=Base)
CreateSchemaType = TypeVar('CreateSchemaType', bound=BaseModel)
SchemaType = TypeVar('SchemaType', bound=BaseModel)

logger = logging.getLogger(__name__)


class BaseRepository(Generic[ModelType, CreateSchemaType, SchemaType]):
    """Base CRUD Class to work with Generics"""

    model: type[ModelType]
    input_schema: Type[CreateSchemaType]
    schema: Type[SchemaType]

    def __init__(self, conn: Postgres) -> None:
        """Repository object with default methods to CRUD."""
        self.session_factory = conn.session

    async def create(self, *, obj_in: CreateSchemaType) -> SchemaType:
        async with self.session_factory() as db:
            db_obj = self.model(**obj_in.model_dump())

            db.add(db_obj)
            await db.commit()
            await db.refresh(db_obj)

        return self._record_to_entity(db_obj)  # type: ignore

    async def get(self, obj_id: int) -> SchemaType | None:
        async with self.session_factory() as db:
            stmt = select(self.model).filter(self.model.id == obj_id)
            res = await db.execute(stmt)
            db_obj = res.scalar()

        if not db_obj:
            return None
        return self._record_to_entity(db_obj)

    async def get_by_filters(
        self,
        offset: Optional[int] = None,
        limit: Optional[int] = None,
        **kwargs: Any,
    ) -> list[SchemaType]:
        async with self.session_factory() as db:
            stmt = self._build_query(offset, limit, **kwargs)
            stmt.order_by(self.model.created_at.desc())
            res = await db.execute(stmt)
            db_objects = res.scalars().all()
        raw_entities = [self._record_to_entity(db_object) for db_object in db_objects]
        return [entity for entity in raw_entities if entity is not None]

    async def update(
        self,
        obj_id: int,
        obj_in: SchemaType | dict[str, Any],
    ) -> SchemaType:

        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_none=True)

        async with self.session_factory() as db:
            stmt = select(self.model).filter(self.model.id == obj_id)
            res = await db.execute(stmt)
            db_obj = res.scalar()
            for field in update_data:
                if hasattr(db_obj, field):
                    setattr(db_obj, field, update_data[field])
            await db.commit()
            await db.refresh(db_obj)

        return self._record_to_entity(record=db_obj)  # type: ignore

    async def remove(self, *, obj_id: int) -> SchemaType | None:
        async with self.session_factory() as db:
            stmt = select(self.model).filter(self.model.id == obj_id)
            res = await db.execute(stmt)
            db_obj = res.scalar()

            if not db_obj:
                return None

            await db.delete(db_obj)
            await db.commit()

        return self._record_to_entity(db_obj)

    def _record_to_entity(self, record: ModelType) -> Optional[SchemaType]:
        try:
            return self.schema.model_validate(record)
        except ValidationError as exc:
            logger.error(
                '[%s] Occured %s, Failed to validate record: %s',
                self.__class__.__name__,
                str(exc),
                str(record),
            )
        return None

    def _build_query(
        self,
        offset: Optional[int] = None,
        limit: Optional[int] = None,
        **kwargs: Any,
    ) -> Select[Any]:
        stmt = select(self.model)

        for attr_name, attr_value in kwargs.items():
            if hasattr(self.model, attr_name):
                stmt = stmt.where(getattr(self.model, attr_name) == attr_value)
            elif '__' in attr_name:
                field_name, condition = attr_name.split('__')
                stmt = self._add_complex_condition(
                    stmt, field_name, condition, attr_value
                )

        if offset is not None:
            stmt = stmt.offset(offset)

        if limit is not None:
            stmt = stmt.limit(limit)

        return stmt

    def _add_complex_condition(
        self,
        stmt: Select[Any],
        attr_name: str,
        condition: str,
        attr_value: Any,
    ) -> Select[Any]:
        db_attr = getattr(self.model, attr_name)
        match condition:  # noqa: WPS242
            case 'gte':
                stmt = stmt.where(db_attr >= attr_value)
            case 'gt':
                stmt = stmt.where(db_attr > attr_value)
            case 'lte':
                stmt = stmt.where(db_attr <= attr_value)
            case 'lt':
                stmt = stmt.where(db_attr <= attr_value)
            case 'endswith':
                stmt = stmt.where(db_attr.ilike(f'{attr_value}%'))
            case 'startswith':
                stmt = stmt.where(db_attr.ilike(f'%{attr_value}'))
            case 'contains':
                stmt = stmt.where(db_attr.ilike(f'%{attr_value}%'))
            case _:
                stmt = stmt

        return stmt
