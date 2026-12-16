"""seed roles

Revision ID: 82a2099fbc3f
Revises: 06b429121214
Create Date: 2026-12-15 15:13:25.107652

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '82a2099fbc3f'
down_revision: Union[str, Sequence[str], None] = '06b429121214'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


roles = sa.table("roles", sa.column("nom", sa.String))
NOMS = ["CLIENT", "GESTIONNAIRE", "ADMIN"]


def upgrade() -> None:
    op.bulk_insert(roles, [{"nom": nom} for nom in NOMS])


def downgrade() -> None:
    op.execute(roles.delete().where(roles.c.nom.in_(NOMS)))
