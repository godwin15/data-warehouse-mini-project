import logging
import re

from typing import Literal

from pydantic import BaseModel, Field

from app.services.interpretation import interpret_question

from app.services.guardrails import (
    is_supported_question,
    extract_metrics,
    extract_years,
    extract_quarters
)


logger = logging.getLogger(__name__)


class QuestionIntent(BaseModel):

    in_scope: bool

    intent: Literal[
        "lookup",
        "comparison",
        "trend",
        "aggregation",
        "unsupported"
    ]

    metrics: list[
        Literal[
            "temperature",
            "humidity",
            "precipitation"
        ]
    ] = Field(default_factory=list)

    year: int | None = None

    quarters: list[
        Literal[1, 2, 3, 4]
    ] = Field(default_factory=list)

    operation: Literal[
        "value",
        "difference",
        "max",
        "min",
        "mean",
        "sum",
        "trend"
    ] | None = None


OPERATION_INTENTS = {
    "value": "lookup",
    "difference": "comparison",
    "max": "aggregation",
    "min": "aggregation",
    "mean": "aggregation",
    "sum": "aggregation",
    "trend": "trend"
}


def resolve_operation(
    question: str,
    quarters: list[int]
) -> str | None:

    question = question.lower()

    if re.search(
        r"\b(highest|maximum|warmest|hottest|most|greatest)\b",
        question
    ):
        return "max"

    if re.search(
        r"\b(lowest|minimum|coldest|least|smallest)\b",
        question
    ):
        return "min"

    if re.search(
        r"\b(compare|comparison|difference|versus|vs)\b",
        question
    ):
        return "difference"

    if re.search(
        r"\b(change|changed)\b",
        question
    ) and len(quarters) == 2:
        return "difference"

    if re.search(
        r"\b(trend|over time|across quarters)\b",
        question
    ):
        return "trend"

    if re.search(
        r"\b(annual average|yearly average|average across|average of all)\b",
        question
    ):
        return "mean"

    if re.search(
        r"\b(total|sum|combined)\b",
        question
    ) and not quarters:
        return "sum"

    return None


def validate_operation(
    operation: str,
    metrics: list[str],
    quarters: list[int]
) -> bool:

    if operation not in OPERATION_INTENTS:
        return False

    if operation == "value" and len(quarters) > 1:
        return False

    if operation == "difference" and len(quarters) > 2:
        return False

    if operation == "sum":
        if any(
            metric != "precipitation"
            for metric in metrics
        ):
            return False

    if operation in ("mean", "trend"):
        if len(quarters) == 1:
            return False

    return True


def parse_question(question: str) -> QuestionIntent:

    unsupported = QuestionIntent(
        in_scope=False,
        intent="unsupported"
    )

    # Layer 1: deterministic scope validation
    if not is_supported_question(question):
        return unsupported

    metrics = extract_metrics(question)
    years = extract_years(question)
    quarters = extract_quarters(question)

    # Layer 2: explicit analytical instructions
    rule_operation = resolve_operation(
        question,
        quarters
    )

    # Layer 3: LLM semantic interpretation
    llm_operation = None

    try:

        interpretation = interpret_question(question)

        llm_operation = interpretation.operation

        logger.info(
            "LLM operation: %s",
            llm_operation
        )

    except Exception:

        logger.warning(
            "LLM interpretation failed.",
            exc_info=True
        )

    # Layer 4: resolve interpretation
    if rule_operation is not None:

        operation = rule_operation

        if llm_operation != rule_operation:
            logger.info(
                "Rule override: %s -> %s",
                llm_operation,
                rule_operation
            )

    elif llm_operation in OPERATION_INTENTS:

        operation = llm_operation

        logger.info(
            "Using LLM interpretation: %s",
            operation
        )

    else:

        return unsupported

    # Layer 5: operation validation
    if not validate_operation(
        operation,
        metrics,
        quarters
    ):
        return unsupported

    return QuestionIntent(
        in_scope=True,
        intent=OPERATION_INTENTS[operation],
        operation=operation,
        metrics=metrics,
        year=years[0] if years else None,
        quarters=quarters
    )