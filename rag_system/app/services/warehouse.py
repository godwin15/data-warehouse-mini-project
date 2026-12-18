from sqlalchemy import create_engine, text

from app.core.config import settings


engine = create_engine(
    settings.database_url,
    pool_pre_ping=True
)


def get_weather_records() -> list[dict]:
    query = text("""
        SELECT *
        FROM weather_records
        ORDER BY year, quarter
    """)

    with engine.connect() as connection:
        result = connection.execute(query)

        return [
            dict(row)
            for row in result.mappings()
        ]
