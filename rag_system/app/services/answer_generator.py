import json
import logging

from app.services.llm import generate_response

from app.services.generation import (
    generate_candidate_answer
)

from app.services.answer_validator import (
    validate_answer
)


logger = logging.getLogger(__name__)


METRIC_LABELS = {
    "temperature": "average temperature",
    "humidity": "average humidity",
    "precipitation": "precipitation"
}


def format_value(value: float, unit: str) -> str:
    if unit == "%":
        return f"{value:g}%"

    return f"{value:g} {unit}"


def build_verified_statements(data: dict) -> list[str]:

    statements = []
    operation = data["operation"]
    year = data["year"]

    for metric, details in data["results"].items():

        label = METRIC_LABELS[metric]
        unit = details["unit"]
        result = details["result"]

        if operation == "value":

            value = format_value(result["value"], unit)

            statement = (
                f"The {label} in Q{result['quarter']} "
                f"of {year} was {value}."
            )

        elif operation == "difference":

            difference = result["difference"]

            first = format_value(
                result["from_value"], unit
            )

            second = format_value(
                result["to_value"], unit
            )

            change = format_value(
                abs(difference),
                result["difference_unit"]
            )

            period = (
                f"From Q{result['from_quarter']} "
                f"to Q{result['to_quarter']} of {year}"
            )

            if difference == 0:
                statement = (
                    f"{period}, {label} remained "
                    f"unchanged at {first}."
                )

            else:
                direction = (
                    "increased" if difference > 0
                    else "decreased"
                )

                statement = (
                    f"{period}, {label} {direction} "
                    f"by {change}, from {first} "
                    f"to {second}."
                )

        elif operation in ("max", "min"):

            extreme = (
                "highest" if operation == "max"
                else "lowest"
            )

            quarters = ", ".join(
                f"Q{quarter}"
                for quarter in result["quarters"]
            )

            value = format_value(result["value"], unit)

            statement = (
                f"The {extreme} quarterly {label} "
                f"in {year} was {value}, "
                f"recorded in {quarters}."
            )

        elif operation == "mean":

            value = format_value(result["value"], unit)

            statement = (
                f"The unweighted mean of quarterly "
                f"{label} values in {year} was {value}."
            )

        elif operation == "sum":

            value = format_value(result["value"], unit)

            statement = (
                f"The total {label} across the "
                f"selected quarters of {year} "
                f"was {value}."
            )

        elif operation == "trend":

            values = ", ".join(
                f"Q{item['quarter']}: "
                f"{format_value(item['value'], unit)}"
                for item in result["values"]
            )

            change = result["overall_change"]

            change_value = format_value(
                abs(change),
                result["change_unit"]
            )

            first_quarter = result["values"][0]["quarter"]

            last_quarter = result["values"][-1]["quarter"]

            if change > 0:

                summary = (
                    f"Overall, {label} increased by "
                    f"{change_value} from Q{first_quarter} "
                    f"to Q{last_quarter}."
                )

            elif change < 0:

                summary = (
                    f"Overall, {label} decreased by "
                    f"{change_value} from Q{first_quarter} "
                    f"to Q{last_quarter}."
                )

            else:

                summary = (
                    f"Overall, {label} had no net change "
                    f"from Q{first_quarter} to Q{last_quarter}."
                )

            statement = (
                f"The quarterly {label} values "
                f"in {year} were {values}. "
                f"{summary}"
            )

        else:
            raise ValueError("Unsupported operation.")

        statements.append(statement)

    return statements


ANSWER_SYSTEM_PROMPT = """
You are a data warehouse reporting assistant.

You will receive a user question and verified
factual statements.

Select the most appropriate presentation style.

Allowed styles:
- paragraph
- bullets

Use bullets for multiple distinct findings.
Use paragraph for simple answers.

Do not rewrite facts.
Do not introduce new information.
Do not perform calculations.

Return only a JSON object containing
a field named style.
"""

def generate_grounded_answer(
    question: str,
    data: dict
) -> str:

    if data["status"] != "success":

        return data["message"]

    statements = build_verified_statements(data)

    location = data["location"]

    introduction = (
        f"Based on the warehouse data "
        f"for {location}:"
    )

    # Construct a reliable fallback answer

    if len(statements) > 1:

        body = "\n".join(
            f"- {statement}"
            for statement in statements
        )

    else:

        body = " ".join(statements)

    fallback_answer = (
        f"{introduction}\n\n{body}"
    )

    answer = fallback_answer

    try:

        candidate = generate_candidate_answer(
            question=question,
            location=location,
            statements=statements
        )

        validation = validate_answer(
            candidate=candidate,
            statements=statements,
            location=location
        )

        if validation["valid"]:

            answer = candidate

            logger.info(
                "LLM generated answer accepted."
            )

        else:

            logger.warning(
                "LLM answer rejected: %s",
                validation["errors"]
            )

            logger.info(
                "Using deterministic fallback."
            )

    except Exception:

        logger.warning(
            "LLM generation failed. "
            "Using deterministic fallback.",
            exc_info=True
        )

    # Always disclose synthetic data

    if any(
        source["is_synthetic"]
        for source in data["sources"]
    ):

        answer += (
            "\n\nNote: These results are based "
            "on synthetic demonstration data."
        )

    return answer