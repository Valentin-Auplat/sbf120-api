"""rename_chunk_to_chunks

Revision ID: 85ec8e983207
Revises: 901af8b5253f
Create Date: 2026-04-28 15:16:07.519214

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '85ec8e983207'
down_revision: Union[str, Sequence[str], None] = '901af8b5253f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.rename_table('chunk', 'chunks')

def downgrade():
    op.rename_table('chunks', 'chunk')
