from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from math import ceil
from typing import Annotated, Any

from fastapi import Query
from pydantic import BaseModel
from sqlalchemy import Select, func, select
from sqlalchemy.orm import InstrumentedAttribute, Session

from app.core.exceptions import InvalidRequestException


class SortOrder(StrEnum):
    ASC = "asc"
    DESC = "desc"


@dataclass(frozen=True)
class PageParams:
    page: int = 1
    size: int = 20
    sort: str = "id"
    order: SortOrder = SortOrder.ASC

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size


def get_page_params(
    page: Annotated[int, Query(ge=1, le=1_000_000)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 20,
    sort: Annotated[str, Query()] = "id",
    order: Annotated[SortOrder, Query()] = SortOrder.ASC,
) -> PageParams:
    return PageParams(page=page, size=size, sort=sort, order=order)


class Page[T](BaseModel):
    items: list[T]
    total: int
    page: int
    size: int
    pages: int

    @classmethod
    def create(cls, items: Sequence[T], total: int, params: PageParams) -> "Page[T]":
        return cls(
            items=list(items),
            total=total,
            page=params.page,
            size=params.size,
            pages=ceil(total / params.size),
        )


def paginate[M](
    session: Session,
    statement: Select[tuple[M]],
    params: PageParams,
    sortable: Mapping[str, InstrumentedAttribute[Any]],
) -> tuple[Sequence[M], int]:
    if params.sort not in sortable:
        allowed = ", ".join(sortable)
        raise InvalidRequestException(f"Tri impossible sur '{params.sort}'. Champs autorisés : {allowed}.")

    column = sortable[params.sort]
    direction = column.desc() if params.order is SortOrder.DESC else column.asc()

    total = session.scalar(select(func.count()).select_from(statement.order_by(None).subquery())) or 0
    items = session.scalars(
        statement.order_by(direction, sortable["id"]).offset(params.offset).limit(params.size)
    ).all()
    return items, total
