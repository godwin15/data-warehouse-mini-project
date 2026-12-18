import pytest

from app.services.answer_validator import (
    validate_answer
)


STATEMENTS = [
    "From Q1 to Q3 of 2025, average temperature "
    "increased by 16 °C, from 12 °C to 28 °C."
]


@pytest.mark.parametrize(
    "candidate, expected",
    [
        # Correct answer
        (
            STATEMENTS[0],
            True
        ),

        # Incorrect numerical value
        (
            "From Q1 to Q3 of 2025, average temperature "
            "increased by 18 °C, from 12 °C to 28 °C.",
            False
        ),

        # Incorrect direction
        (
            "From Q1 to Q3 of 2025, average temperature "
            "decreased by 16 °C, from 12 °C to 28 °C.",
            False
        ),

        # Incorrect measurement unit
        (
            "From Q1 to Q3 of 2025, average temperature "
            "increased by 16 °F, from 12 °F to 28 °F.",
            False
        ),

        # Incorrect year
        (
            "From Q1 to Q3 of 2024, average temperature "
            "increased by 16 °C, from 12 °C to 28 °C.",
            False
        ),

        # Incorrect quarter
        (
            "From Q1 to Q4 of 2025, average temperature "
            "increased by 16 °C, from 12 °C to 28 °C.",
            False
        ),

        # Missing information
        (
            "The temperature increased by 16 °C.",
            False
        ),

        # Unsupported explanation
        (
            STATEMENTS[0] +
            " This was caused by climate change.",
            False
        ),

        # False refusal
        (
            "There is not enough information.",
            False
        ),

        # Empty answer
        (
            "",
            False
        ),

        # Correct numbers but incorrect location
        (
            "Based on the warehouse data for Boston: "
            + STATEMENTS[0],
            False
        ),

        # Correct answer with location
        (
            "Based on the warehouse data for Rochester: "
            + STATEMENTS[0],
            True
        )
    ]
)
def test_answer_validation(candidate, expected):

    result = validate_answer(
        candidate=candidate,
        statements=STATEMENTS,
        location="Rochester"
    )

    assert result["valid"] == expected