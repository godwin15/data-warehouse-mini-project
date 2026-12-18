CREATE TABLE IF NOT EXISTS weather_records (
    id SERIAL PRIMARY KEY,
    location VARCHAR(100) NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    avg_temperature_c NUMERIC(5, 2) NOT NULL,
    avg_humidity_pct NUMERIC(5, 2) NOT NULL,
    total_precipitation_mm NUMERIC(8, 2) NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (location, year, quarter)
);

INSERT INTO weather_records (
    location,
    year,
    quarter,
    avg_temperature_c,
    avg_humidity_pct,
    total_precipitation_mm
)
VALUES
    ('Rochester', 2024, 1, 10, 68, 220),
    ('Rochester', 2024, 2, 19, 58, 245),
    ('Rochester', 2024, 3, 27, 48, 180),
    ('Rochester', 2024, 4, 8, 72, 260),
    ('Rochester', 2025, 1, 12, 65, 210),
    ('Rochester', 2025, 2, 21, 55, 230),
    ('Rochester', 2025, 3, 28, 45, 175),
    ('Rochester', 2025, 4, 9, 70, 250)
ON CONFLICT (location, year, quarter) DO NOTHING;