"""seed first admin

Revision ID: 3b1aabb2679d
Revises: 82a2099fbc3f
Create Date: 2026-12-16 14:13:38.295594

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = '3b1aabb2679d'
down_revision: Union[str, Sequence[str], None] = '82a2099fbc3f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


roles = sa.table("roles", sa.column("id", sa.Integer), sa.column("nom", sa.String))
users = sa.table(
    "users",
    sa.column("nom", sa.String),
    sa.column("prenom", sa.String),
    sa.column("email", sa.String),
    sa.column("statut", sa.String),
    sa.column("id_role", sa.Integer),
)
EMAIL = "admin@finbank.ma"


def upgrade() -> None:
    id_role = sa.select(roles.c.id).where(roles.c.nom == "ADMIN").scalar_subquery()
    op.execute(
        users.insert().values(
            nom="Admin", prenom="FinBank", email=EMAIL, statut="ACTIF", id_role=id_role
        )
    )


def downgrade() -> None:
    op.execute(users.delete().where(users.c.email == EMAIL))
