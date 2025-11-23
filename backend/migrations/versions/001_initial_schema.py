"""Initial schema with analysis_results table

Revision ID: 001
Revises: 
Create Date: 2025-11-21

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create analysis_results table with indexes and constraints."""
    
    # Create analysis_results table
    op.create_table(
        'analysis_results',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, primary_key=True),
        sa.Column('language', sa.String(length=20), nullable=False),
        sa.Column('code', sa.Text(), nullable=False),
        sa.Column('score', sa.Integer(), nullable=False),
        sa.Column('risk', sa.String(length=10), nullable=False),
        sa.Column('explanation', sa.Text(), nullable=False),
        sa.Column('suggestions', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id'),
        sa.CheckConstraint('score >= 0 AND score <= 100', name='valid_score'),
        sa.CheckConstraint("risk IN ('Low', 'Medium', 'High')", name='valid_risk')
    )
    
    # Create index on language for filtering
    op.create_index('ix_analysis_results_language', 'analysis_results', ['language'])
    
    # Create index on created_at for sorting recent results
    op.create_index('ix_analysis_results_created_at', 'analysis_results', ['created_at'])
    
    # Create descending index on created_at for efficient recent queries
    op.create_index(
        'idx_created_at_desc',
        'analysis_results',
        ['created_at'],
        postgresql_ops={'created_at': 'DESC'}
    )


def downgrade() -> None:
    """Drop analysis_results table and all indexes."""
    
    # Drop indexes
    op.drop_index('idx_created_at_desc', table_name='analysis_results')
    op.drop_index('ix_analysis_results_created_at', table_name='analysis_results')
    op.drop_index('ix_analysis_results_language', table_name='analysis_results')
    
    # Drop table
    op.drop_table('analysis_results')
