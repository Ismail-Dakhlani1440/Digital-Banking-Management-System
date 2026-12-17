from typing import Annotated

from fastapi import Depends, Path, Query

from app.core.pagination import PageParams, get_page_params

MAX_ID = 2_147_483_647

IdPath = Annotated[int, Path(ge=1, le=MAX_ID)]
IdFilter = Annotated[int | None, Query(ge=1, le=MAX_ID)]
Search = Annotated[str | None, Query(max_length=100, description="Recherche par mot-clé")]
Pagination = Annotated[PageParams, Depends(get_page_params)]
