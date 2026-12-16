"""create roles and users

Revision ID: 06b429121214
Revises: 
Create Date: 2026-12-15 15:13:23.373324

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '06b429121214'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('roles',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('nom', sa.Enum('CLIENT', 'GESTIONNAIRE', 'ADMIN', name='nom_role', native_enum=False, create_constraint=True, length=20), nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_roles')),
    sa.UniqueConstraint('nom', name=op.f('uq_roles_nom'))
    )
    op.create_table('users',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('nom', sa.String(length=100), nullable=False),
    sa.Column('prenom', sa.String(length=100), nullable=False),
    sa.Column('email', sa.String(length=255), nullable=False),
    sa.Column('statut', sa.Enum('ACTIF', 'BLOQUE', name='statut_user', native_enum=False, create_constraint=True, length=20), nullable=False),
    sa.Column('id_role', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(['id_role'], ['roles.id'], name=op.f('fk_users_id_role_roles')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_users')),
    sa.UniqueConstraint('email', name=op.f('uq_users_email'))
    )


def downgrade() -> None:
    op.drop_table('users')
    op.drop_table('roles')
