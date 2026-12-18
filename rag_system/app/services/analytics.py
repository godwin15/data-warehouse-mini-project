from statistics import mean

from app.services.question_parser import QuestionIntent


METRIC_FIELDS = {
    "temperature": "avg_temperature_c",
    "humidity": "avg_humidity_pct",
    "precipitation": "total_precipitation_mm"
}


METRIC_UNITS = {
    "temperature": "°C",
    "humidity": "%",
    "precipitation": "mm"
}


def calculate_results(
    intent: QuestionIntent,
    documents: list[dict]
) -> dict:

    if not documents:
        raise ValueError("No matching records found.")

    records = sorted(
        [document["payload"] for document in documents],
        key=lambda record: record["quarter"]
    )

    results = {}

    for metric in intent.metrics:

        field = METRIC_FIELDS[metric]
        unit = METRIC_UNITS[metric]

        values = [
            {
                "quarter": record["quarter"],
                "value": record[field]
            }
            for record in records
        ]

        operation = intent.operation

        if operation == "value":

            if len(values) != 1:
                raise ValueError(
                    "Lookup requires exactly one record."
                )

            result = values[0]

        elif operation == "difference":

            if len(values) != 2:
                raise ValueError(
                    "Comparison requires two records."
                )

            first = next(
                item for item in values
                if item["quarter"] == intent.quarters[0]
            )

            second = next(
                item for item in values
                if item["quarter"] == intent.quarters[1]
            )

            result = {
                "from_quarter": first["quarter"],
                "to_quarter": second["quarter"],
                "from_value": first["value"],
                "to_value": second["value"],
                "difference": round(
                    second["value"] - first["value"], 2
                ),
                "difference_unit": (
                    "percentage points"
                    if metric == "humidity"
                    else unit
                )
            }

        elif operation in ("max", "min"):

            function = max if operation == "max" else min

            extreme = function(
                item["value"] for item in values
            )

            result = {
                "value": extreme,
                "quarters": [
                    item["quarter"]
                    for item in values
                    if item["value"] == extreme
                ]
            }

        elif operation == "mean":

            result = {
                "value": round(
                    mean(item["value"] for item in values),
                    2
                ),
                "method": "unweighted quarterly mean"
            }

        elif operation == "sum":

            if metric != "precipitation":
                raise ValueError(
                    f"Summation is unsupported for {metric}."
                )

            result = {
                "value": round(
                    sum(item["value"] for item in values),
                    2
                )
            }

        elif operation == "trend":

            result = {
                "values": values,
                "overall_change": round(
                    values[-1]["value"] - values[0]["value"],
                    2
                ),
                "change_unit": (
                    "percentage points"
                    if metric == "humidity"
                    else unit
                )
            }

        else:
            raise ValueError("Unsupported operation.")

        results[metric] = {
            "unit": unit,
            "result": result
        }

    return results