from collections.abc import Generator

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from app.core.exceptions import InvalidRequestException
from app.core.pagination import Page, PageParams, SortOrder, get_page_params, paginate


class Base(DeclarativeBase):
    pass


class Item(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str]


SORTABLE = {"id": Item.id, "nom": Item.nom}


@pytest.fixture
def session() -> Generator[Session, None, None]:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all(Item(id=i, nom="A" if i <= 3 else "B") for i in range(1, 6))
        session.flush()
        yield session


def ids(session: Session, params: PageParams) -> tuple[list[int], int]:
    items, total = paginate(session, select(Item), params, SORTABLE)
    return [item.id for item in items], total


def test_pages(session: Session) -> None:
    assert ids(session, PageParams(page=1, size=2)) == ([1, 2], 5)
    assert ids(session, PageParams(page=3, size=2)) == ([5], 5)
    assert ids(session, PageParams(page=4, size=2)) == ([], 5)


def test_sort_uses_id_when_values_are_equal(session: Session) -> None:
    params = PageParams(sort="nom", order=SortOrder.DESC)

    assert ids(session, params) == ([4, 5, 1, 2, 3], 5)


def test_total_follows_the_filter(session: Session) -> None:
    statement = select(Item).where(Item.nom == "A")

    assert paginate(session, statement, PageParams(size=1), SORTABLE)[1] == 3


def test_unknown_sort_is_refused(session: Session) -> None:
    with pytest.raises(InvalidRequestException):
        paginate(session, select(Item), PageParams(sort="mot_de_passe"), SORTABLE)


@pytest.mark.parametrize(("total", "pages"), [(0, 0), (1, 1), (20, 1), (21, 2)])
def test_number_of_pages(total: int, pages: int) -> None:
    assert Page[int].create([], total, PageParams(size=20)).pages == pages


@pytest.mark.parametrize("query", ["page=0", "size=0", "size=101", "order=autre"])
def test_invalid_params_are_refused(query: str) -> None:
    app = FastAPI()

    @app.get("/test")
    def route(params: PageParams = Depends(get_page_params)) -> int:
        return params.offset

    client = TestClient(app)
    assert client.get(f"/test?{query}").status_code == 422
    assert client.get("/test?page=3&size=10").json() == 20
