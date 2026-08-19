"""fix default sauce and spice stock for integration tests

Revision ID: 1ac387263df0
Revises: b2c18486eaa8
Create Date: 2026-07-07 15:12:53.949918

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '1ac387263df0'
down_revision = 'b2c18486eaa8'
branch_labels = None
depends_on = None


def upgrade():

    op.execute("""
               UPDATE spice
               SET stock = 10000
               WHERE id = '22222222-2222-2222-2222-222222222222'::uuid;
               """)

    op.execute("""
               UPDATE sauce
               SET stock = 10000
               WHERE id = '11111111-1111-1111-1111-111111111111'::uuid;
               """)


def downgrade():

    op.execute("""
               UPDATE spice
               SET stock = 1
               WHERE id = '22222222-2222-2222-2222-222222222222'::uuid;
               """)

    op.execute("""
               UPDATE sauce
               SET stock = 1
               WHERE id = '11111111-1111-1111-1111-111111111111'::uuid;
               """)