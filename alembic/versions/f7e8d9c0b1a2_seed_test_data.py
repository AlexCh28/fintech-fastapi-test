"""seed_test_data

Revision ID: f7e8d9c0b1a2
Revises: a1b2c3d4e5f6
Create Date: 2026-02-19 14:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "f7e8d9c0b1a2"
down_revision: Union[str, Sequence[str], None] = "a1b2c3d4e5f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _setval(conn, table: str, column: str = "id") -> None:
    conn.execute(
        sa.text(
            "SELECT setval(pg_get_serial_sequence(:table, :column), "
            "COALESCE((SELECT MAX(id) FROM " + table + "), 1))"
        ),
        {"table": table, "column": column},
    )


def upgrade() -> None:
    """Insert test data: buildings, activities, organizations, phones, links."""
    conn = op.get_bind()

    # 1. Buildings (15) — Москва и окрестности
    op.execute(
        sa.text("""
            INSERT INTO buildings (id, address, latitude, longitude, created_at, updated_at)
            VALUES
                (1, 'ул. Тверская, 1', 55.7558, 37.6173, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (2, 'ул. Арбат, 10', 55.7522, 37.5915, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (3, 'Красная площадь, 3', 55.7539, 37.6208, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (4, 'ул. Маросейка, 15', 55.7574, 37.6350, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (5, 'Кутузовский проспект, 21', 55.7415, 37.5344, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (6, 'ул. Ленина, 5', 55.7512, 37.6185, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (7, 'пр. Мира, 100', 55.7810, 37.6332, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (8, 'Ленинский проспект, 50', 55.6910, 37.5862, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (9, 'ул. Пятницкая, 20', 55.7410, 37.6280, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (10, 'ул. Большая Дмитровка, 7', 55.7625, 37.6130, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (11, 'ул. Петровка, 38', 55.7680, 37.6145, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (12, 'Садовническая наб., 82', 55.7350, 37.6380, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (13, 'ул. Вавилова, 69', 55.6990, 37.5850, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (14, 'ул. Никольская, 10', 55.7555, 37.6250, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (15, 'ул. Мясницкая, 24', 55.7610, 37.6320, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        """)
    )
    _setval(conn, "buildings")

    # 2. Activities — дерево (уровни 1–3). Сначала корневые (level=1), потом дочерние.
    op.execute(
        sa.text("""
            INSERT INTO activities (id, name, parent_id, level, created_at, updated_at)
            VALUES
                (1, 'Торговля', NULL, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (2, 'Услуги', NULL, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (3, 'Производство', NULL, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (4, 'Финансы', NULL, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (5, 'IT и связь', NULL, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (6, 'Розничная торговля', 1, 2, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (7, 'Оптовая торговля', 1, 2, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (8, 'Общественное питание', 2, 2, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (9, 'Консалтинг', 2, 2, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (10, 'Разработка ПО', 5, 2, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (11, 'Продукты питания', 6, 3, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (12, 'Одежда и обувь', 6, 3, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (13, 'Бытовая техника', 6, 3, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (14, 'Рестораны', 8, 3, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (15, 'Кафе', 8, 3, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (16, 'Юридические услуги', 9, 3, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (17, 'Бухгалтерия', 9, 3, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (18, 'Веб-разработка', 10, 3, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (19, 'Мобильные приложения', 10, 3, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (20, 'Металлообработка', 3, 2, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        """)
    )
    _setval(conn, "activities")

    # 3. Organizations (15)
    op.execute(
        sa.text("""
            INSERT INTO organizations (id, name, building_id, created_at, updated_at)
            VALUES
                (1, 'ООО Рога и Копыта', 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (2, 'ИП Иванов Сервис', 2, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (3, 'АО Торговая сеть Пятёрочка', 3, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (4, 'ООО Арбат Ресторан', 4, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (5, 'ЗАО Технопром', 5, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (6, 'ООО ФинКонсалт', 6, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (7, 'ИП Петров Разработки', 7, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (8, 'ООО СтройМастер', 8, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (9, 'АО Банк Столичный', 9, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (10, 'ООО Кофейня у метро', 10, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (11, 'ИП Сидорова Юрист', 11, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (12, 'ООО ВебСтудия', 12, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (13, 'ООО Магнит розница', 13, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (14, 'ООО МеталлСервис', 14, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
                (15, 'ООО Бухгалтерский центр', 15, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        """)
    )
    _setval(conn, "organizations")

    # 4. Phone numbers (2–3 на организацию, всего ~40)
    op.execute(
        sa.text("""
            INSERT INTO phone_numbers (phone, organization_id, created_at, updated_at)
            SELECT phone, org_id, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
            FROM (VALUES
                ('+7 (495) 111-11-01', 1), ('+7 (495) 111-11-02', 1),
                ('+7 (495) 222-22-01', 2), ('+7 (495) 222-22-02', 2), ('+7 (495) 222-22-03', 2),
                ('+7 (495) 333-33-01', 3), ('+7 (495) 333-33-02', 3),
                ('+7 (495) 444-44-01', 4), ('+7 (495) 444-44-02', 4),
                ('+7 (495) 555-55-01', 5), ('+7 (495) 555-55-02', 5), ('+7 (495) 555-55-03', 5),
                ('+7 (495) 666-66-01', 6), ('+7 (495) 666-66-02', 6),
                ('+7 (495) 777-77-01', 7), ('+7 (495) 777-77-02', 7),
                ('+7 (495) 888-88-01', 8), ('+7 (495) 888-88-02', 8),
                ('+7 (495) 999-99-01', 9), ('+7 (495) 999-99-02', 9), ('+7 (495) 999-99-03', 9),
                ('+7 (495) 100-00-01', 10), ('+7 (495) 100-00-02', 10),
                ('+7 (495) 200-00-01', 11), ('+7 (495) 200-00-02', 11),
                ('+7 (495) 300-00-01', 12), ('+7 (495) 300-00-02', 12), ('+7 (495) 300-00-03', 12),
                ('+7 (495) 400-00-01', 13), ('+7 (495) 400-00-02', 13),
                ('+7 (495) 500-00-01', 14), ('+7 (495) 500-00-02', 14),
                ('+7 (495) 600-00-01', 15), ('+7 (495) 600-00-02', 15), ('+7 (495) 600-00-03', 15)
            ) AS t(phone, org_id)
        """)
    )

    # 5. organization_activities (связь организаций с видами деятельности)
    op.execute(
        sa.text("""
            INSERT INTO organization_activities (organization_id, activity_id)
            VALUES
                (1, 1), (1, 6), (1, 7),
                (2, 2), (2, 9),
                (3, 1), (3, 6), (3, 11),
                (4, 2), (4, 8), (4, 14),
                (5, 3), (5, 20),
                (6, 4), (6, 9), (6, 16), (6, 17),
                (7, 5), (7, 10), (7, 18), (7, 19),
                (8, 3),
                (9, 4),
                (10, 2), (10, 8), (10, 15),
                (11, 2), (11, 9), (11, 16),
                (12, 5), (12, 10), (12, 18),
                (13, 1), (13, 6), (13, 11),
                (14, 3), (14, 20),
                (15, 2), (15, 9), (15, 17)
        """)
    )


def downgrade() -> None:
    """Remove seeded test data (by id ranges)."""
    conn = op.get_bind()

    op.execute(sa.text("DELETE FROM organization_activities WHERE organization_id BETWEEN 1 AND 15"))
    op.execute(sa.text("DELETE FROM phone_numbers WHERE organization_id BETWEEN 1 AND 15"))
    op.execute(sa.text("DELETE FROM organizations WHERE id BETWEEN 1 AND 15"))
    op.execute(sa.text("DELETE FROM activities WHERE id BETWEEN 1 AND 20"))
    op.execute(sa.text("DELETE FROM buildings WHERE id BETWEEN 1 AND 15"))

    # Reset sequences so next inserts get correct ids
    for table in ("phone_numbers", "organizations", "activities", "buildings"):
        conn.execute(
            sa.text(
                "SELECT setval(pg_get_serial_sequence(:t, 'id'), 1)"
            ),
            {"t": table},
        )
