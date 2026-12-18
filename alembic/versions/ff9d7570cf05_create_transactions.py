"""create transactions

Revision ID: ff9d7570cf05
Revises: fed8a4bcb744
Create Date: 2026-12-17 15:12:46.047448

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'ff9d7570cf05'
down_revision: Union[str, Sequence[str], None] = 'fed8a4bcb744'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('transactions',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('type', sa.Enum('DEPOT', 'RETRAIT', 'VIREMENT', name='type_transaction', native_enum=False, create_constraint=True, length=20), nullable=False),
    sa.Column('montant', sa.Numeric(precision=12, scale=2), nullable=False),
    sa.Column('date', sa.DateTime(timezone=True), nullable=False),
    sa.Column('motif', sa.String(length=255), nullable=True),
    sa.CheckConstraint('montant > 0', name=op.f('ck_transactions_montant_positif')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_transactions'))
    )
    op.create_index(op.f('ix_transactions_date'), 'transactions', ['date'], unique=False)
    op.create_table('depots',
    sa.Column('id_transaction', sa.Integer(), nullable=False),
    sa.Column('id_compte', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(['id_compte'], ['comptes.id'], name=op.f('fk_depots_id_compte_comptes')),
    sa.ForeignKeyConstraint(['id_transaction'], ['transactions.id'], name=op.f('fk_depots_id_transaction_transactions')),
    sa.PrimaryKeyConstraint('id_transaction', name=op.f('pk_depots'))
    )
    op.create_index(op.f('ix_depots_id_compte'), 'depots', ['id_compte'], unique=False)
    op.create_table('retraits',
    sa.Column('id_transaction', sa.Integer(), nullable=False),
    sa.Column('id_compte', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(['id_compte'], ['comptes.id'], name=op.f('fk_retraits_id_compte_comptes')),
    sa.ForeignKeyConstraint(['id_transaction'], ['transactions.id'], name=op.f('fk_retraits_id_transaction_transactions')),
    sa.PrimaryKeyConstraint('id_transaction', name=op.f('pk_retraits'))
    )
    op.create_index(op.f('ix_retraits_id_compte'), 'retraits', ['id_compte'], unique=False)
    op.create_table('virements',
    sa.Column('id_transaction', sa.Integer(), nullable=False),
    sa.Column('id_compte_source', sa.Integer(), nullable=False),
    sa.Column('id_compte_destination', sa.Integer(), nullable=False),
    sa.CheckConstraint('id_compte_source <> id_compte_destination', name=op.f('ck_virements_comptes_distincts')),
    sa.ForeignKeyConstraint(['id_compte_destination'], ['comptes.id'], name=op.f('fk_virements_id_compte_destination_comptes')),
    sa.ForeignKeyConstraint(['id_compte_source'], ['comptes.id'], name=op.f('fk_virements_id_compte_source_comptes')),
    sa.ForeignKeyConstraint(['id_transaction'], ['transactions.id'], name=op.f('fk_virements_id_transaction_transactions')),
    sa.PrimaryKeyConstraint('id_transaction', name=op.f('pk_virements'))
    )
    op.create_index(op.f('ix_virements_id_compte_destination'), 'virements', ['id_compte_destination'], unique=False)
    op.create_index(op.f('ix_virements_id_compte_source'), 'virements', ['id_compte_source'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_virements_id_compte_source'), table_name='virements')
    op.drop_index(op.f('ix_virements_id_compte_destination'), table_name='virements')
    op.drop_table('virements')
    op.drop_index(op.f('ix_retraits_id_compte'), table_name='retraits')
    op.drop_table('retraits')
    op.drop_index(op.f('ix_depots_id_compte'), table_name='depots')
    op.drop_table('depots')
    op.drop_index(op.f('ix_transactions_date'), table_name='transactions')
    op.drop_table('transactions')
