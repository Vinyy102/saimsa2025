"""Merge migration heads

Revision ID: fb573ca8ca72
Revises: 20250921122000, 20250921234500, 20250922150000, 20250923000000, 249006e1b249, 31157cc8802b, 3ebf03e31e40, 64bfe38abc96, c8117a8bb9c9
Create Date: 2025-09-25 08:33:25.281358

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'fb573ca8ca72'
down_revision = ('20250921122000', '20250921234500', '20250922150000', '20250923000000', '249006e1b249', '31157cc8802b', '3ebf03e31e40', '64bfe38abc96', 'c8117a8bb9c9')
branch_labels = None
depends_on = None


def upgrade():
    pass


def downgrade():
    pass
