"""Insert data into products table

Revision ID: c378cfe86a33
Revises: 55e5e7ff1941
Create Date: 2026-11-30 02:21:03.518856

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c378cfe86a33'
down_revision = '55e5e7ff1941'
branch_labels = None
depends_on = None


def upgrade():
    categories_table = sa.table(
        'categories',
        sa.column('id', sa.Integer),
        sa.column('name', sa.String(100))
    )

    products_table = sa.table(
        'products',
        sa.column('id', sa.Integer),
        sa.column('name', sa.String(100)),
        sa.column('price', sa.Float),
        sa.column('active', sa.Boolean),
        sa.column('category_id', sa.Integer)
    )

    # Додаємо нові категорії.
    op.bulk_insert(categories_table, [
        {'id': 3, 'name': 'Books'},
        {'id': 4, 'name': 'Clothing'}
    ])

    # Додаємо початкові товари.
    op.bulk_insert(products_table, [
        {
            'id': 3,
            'name': 'Laptop',
            'price': 1200.0,
            'active': True,
            'category_id': 2
        },
        {
            'id': 4,
            'name': 'Smartphone',
            'price': 800.0,
            'active': True,
            'category_id': 2
        },
        {
            'id': 5,
            'name': 'Novel',
            'price': 20.0,
            'active': True,
            'category_id': 3
        },
        {
            'id': 6,
            'name': 'T-Shirt',
            'price': 15.0,
            'active': True,
            'category_id': 4
        }
    ])



def downgrade():
    products_table = sa.table(
        'products',
        sa.column('id', sa.Integer)
    )

    categories_table = sa.table(
        'categories',
        sa.column('id', sa.Integer)
    )

    # Спочатку видаляємо товари, потім категорії.
    op.execute(
        products_table.delete().where(
            products_table.c.id.in_([3, 4, 5, 6])
        )
    )

    op.execute(
        categories_table.delete().where(
            categories_table.c.id.in_([3, 4])
        )
    )
