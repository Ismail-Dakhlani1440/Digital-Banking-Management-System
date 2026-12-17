from typing import Any

from sqlalchemy import ColumnElement, and_, or_, true
from sqlalchemy.orm import InstrumentedAttribute


def matches_keywords(search: str, *columns: InstrumentedAttribute[Any]) -> ColumnElement[bool]:
    return and_(
        true(),
        *(
            or_(*(column.icontains(word, autoescape=True) for column in columns))
            for word in search.split()
        ),
    )
