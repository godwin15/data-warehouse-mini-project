def transform_weather_record(record: dict) -> dict:
    document = (
        f"Location: {record['location']}. "
        f"Year: {record['year']}. "
        f"Quarter: Q{record['quarter']}. "
        f"Average temperature: "
        f"{record['avg_temperature_c']} degrees Celsius. "
        f"Average humidity: "
        f"{record['avg_humidity_pct']} percent. "
        f"Total precipitation: "
        f"{record['total_precipitation_mm']} millimeters."
    )

    metadata = {
        "record_id": record["id"],
        "location": record["location"],
        "year": record["year"],
        "quarter": record["quarter"],
        "avg_temperature_c": float(
            record["avg_temperature_c"]
        ),
        "avg_humidity_pct": float(
            record["avg_humidity_pct"]
        ),
        "total_precipitation_mm": float(
            record["total_precipitation_mm"]
        ),
        "updated_at": record["updated_at"].isoformat(),
        "source": "weather_records",
        "is_synthetic": True
    }

    return {
        "id": record["id"],
        "text": document,
        "metadata": metadata
    }
