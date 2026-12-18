from unittest.mock import patch

from app.services.answer_generator import (
    generate_grounded_answer
)


QUESTION = (
    "What was the average temperature "
    "in Q1 of 2025?"
)


VERIFIED_STATEMENT = (
    "The average temperature in Q1 "
    "of 2025 was 12 °C."
)


DATA = {
    "status": "success",
    "location": "Rochester",
    "year": 2025,
    "operation": "value",
    "results": {
        "temperature": {
            "unit": "°C",
            "result": {
                "quarter": 1,
                "value": 12.0
            }
        }
    },
    "sources": [
        {
            "record_id": 5,
            "is_synthetic": True
        }
    ]
}


GENERATOR_PATH = (
    "app.services.answer_generator."
    "generate_candidate_answer"
)


def test_valid_candidate_accepted():

    with patch(
        GENERATOR_PATH,
        return_value=VERIFIED_STATEMENT
    ):

        answer = generate_grounded_answer(
            QUESTION,
            DATA
        )

    assert answer.startswith(VERIFIED_STATEMENT)
    assert "synthetic demonstration data" in answer


def test_invalid_candidate_uses_fallback():

    with patch(
        GENERATOR_PATH,
        return_value="The temperature was 99 °C."
    ):

        answer = generate_grounded_answer(
            QUESTION,
            DATA
        )

    assert VERIFIED_STATEMENT in answer
    assert "99" not in answer
    assert "synthetic demonstration data" in answer


def test_llm_failure_uses_fallback():

    with patch(
        GENERATOR_PATH,
        side_effect=RuntimeError("LLM unavailable")
    ):

        answer = generate_grounded_answer(
            QUESTION,
            DATA
        )

    assert VERIFIED_STATEMENT in answer
    assert "synthetic demonstration data" in answer


def test_missing_data_skips_generation():

    data = {
        "status": "no_data",
        "message": "No matching records available."
    }

    with patch(GENERATOR_PATH) as mock_generator:

        answer = generate_grounded_answer(
            QUESTION,
            data
        )

    mock_generator.assert_not_called()

    assert answer == data["message"]


def test_unsupported_question_skips_generation():

    data = {
        "status": "unsupported",
        "message": "Question is outside the supported scope."
    }

    with patch(GENERATOR_PATH) as mock_generator:

        answer = generate_grounded_answer(
            "Give me a pancake recipe.",
            data
        )

    mock_generator.assert_not_called()

    assert answer == data["message"]