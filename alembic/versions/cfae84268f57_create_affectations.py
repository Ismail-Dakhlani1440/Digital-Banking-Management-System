"""create affectations

Revision ID: cfae84268f57
Revises: 3b1aabb2679d
Create Date: 2026-12-17 09:31:36.136808

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'cfae84268f57'
down_revision: Union[str, Sequence[str], None] = '3b1aabb2679d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('affectations',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('id_client', sa.Integer(), nullable=False),
    sa.Column('id_gestionnaire', sa.Integer(), nullable=False),
    sa.Column('date_affectation', sa.DateTime(timezone=True), nullable=False),
    sa.ForeignKeyConstraint(['id_client'], ['users.id'], name=op.f('fk_affectations_id_client_users')),
    sa.ForeignKeyConstraint(['id_gestionnaire'], ['users.id'], name=op.f('fk_affectations_id_gestionnaire_users')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_affectations')),
    sa.UniqueConstraint('id_client', name=op.f('uq_affectations_id_client'))
    )
    op.create_index(op.f('ix_affectations_id_gestionnaire'), 'affectations', ['id_gestionnaire'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_affectations_id_gestionnaire'), table_name='affectations')
    op.drop_table('affectations')
