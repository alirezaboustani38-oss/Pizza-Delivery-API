"""seed default sauce and default spice

Revision ID: 4c24bac0b6ec
Revises: 4a0fc4daa079
Create Date: 2026-07-07 11:07:36.203306

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '4c24bac0b6ec'
down_revision = '4a0fc4daa079'
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        INSERT INTO spice (id, name, price, stock)
        VALUES (
            '22222222-2222-2222-2222-222222222222'::uuid,
            'Default-Spice',
            2.0,
            1
        )
        ON CONFLICT (id) DO NOTHING;
    """)

    op.execute("""
        INSERT INTO sauce (id, name, price, description, spice_id, stock)
        VALUES (
            '11111111-1111-1111-1111-111111111111'::uuid,
            'Default Tomato Sauce',
            0.0,
            'Automatically assigned default sauce',
            '22222222-2222-2222-2222-222222222222'::uuid,
            1
        )
        ON CONFLICT (id) DO NOTHING;
    """)


def downgrade():
    op.execute("""
        DELETE FROM sauce
        WHERE id = '11111111-1111-1111-1111-111111111111'::uuid;
    """)

    op.execute("""
        DELETE FROM spice
        WHERE id = '22222222-2222-2222-2222-222222222222'::uuid;
    """)