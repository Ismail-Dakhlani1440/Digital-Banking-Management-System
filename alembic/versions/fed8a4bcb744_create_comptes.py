"""create comptes

Revision ID: fed8a4bcb744
Revises: cfae84268f57
Create Date: 2026-12-17 09:32:28.796531

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'fed8a4bcb744'
down_revision: Union[str, Sequence[str], None] = 'cfae84268f57'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('comptes',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('numero_compte', sa.String(length=16), nullable=False),
    sa.Column('solde', sa.Numeric(precision=12, scale=2), nullable=False),
    sa.Column('type_compte', sa.Enum('COURANT', 'EPARGNE', name='type_compte', native_enum=False, create_constraint=True, length=20), nullable=False),
    sa.Column('statut', sa.Enum('ACTIF', 'BLOQUE', name='statut_compte', native_enum=False, create_constraint=True, length=20), nullable=False),
    sa.Column('date_ouverture', sa.DateTime(timezone=True), nullable=False),
    sa.Column('id_user', sa.Integer(), nullable=False),
    sa.CheckConstraint('solde >= 0', name=op.f('ck_comptes_solde_positif')),
    sa.ForeignKeyConstraint(['id_user'], ['users.id'], name=op.f('fk_comptes_id_user_users')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_comptes')),
    sa.UniqueConstraint('id_user', 'type_compte', name=op.f('uq_comptes_id_user_type_compte')),
    sa.UniqueConstraint('numero_compte', name=op.f('uq_comptes_numero_compte'))
    )


def downgrade() -> None:
    op.drop_table('comptes')
