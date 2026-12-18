import re
from collections import Counter


def normalize_text(text: str) -> str:

    text = text.casefold()

    text = text.replace("−", "-")
    text = text.replace("–", "-")

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


def extract_numbers(text: str) -> Counter:

    numbers = re.findall(
        r"(?<!\w)-?\d+(?:\.\d+)?",
        text
    )

    return Counter(
        float(number)
        for number in numbers
    )


def extract_quarters(text: str) -> set[str]:

    return set(
        re.findall(
            r"\bq[1-4]\b",
            text.lower()
        )
    )


def validate_answer(
    candidate: str,
    statements: list[str],
    location: str
) -> dict:

    errors = []

    candidate_text = normalize_text(candidate)

    verified_text = normalize_text(
        " ".join(statements)
    )

    if not candidate_text:

        errors.append("Empty generated answer.")

    # Check numerical completeness
    expected_numbers = extract_numbers(
        verified_text
    )

    actual_numbers = extract_numbers(
        candidate_text
    )

    missing_numbers = (
        expected_numbers - actual_numbers
    )

    unexpected_numbers = (
        actual_numbers - expected_numbers
    )

    if missing_numbers:

        errors.append(
            f"Missing numerical values: "
            f"{dict(missing_numbers)}"
        )

    if unexpected_numbers:

        errors.append(
            f"Unexpected numerical values: "
            f"{dict(unexpected_numbers)}"
        )

    # Check quarterly references
    expected_quarters = extract_quarters(
        verified_text
    )

    actual_quarters = extract_quarters(
        candidate_text
    )

    if expected_quarters != actual_quarters:

        errors.append(
            "Quarter references do not match."
        )

    # Preserve important statistical qualifications
    required_terms = [
        "unweighted",
        "percentage points",
        "quarterly"
    ]

    for term in required_terms:

        if (
            term in verified_text
            and term not in candidate_text
        ):

            errors.append(
                f"Missing qualification: {term}"
            )

    # Reject false refusals
    refusal_patterns = [
        r"\bnot enough information\b",
        r"\binsufficient information\b",
        r"\bno matching records\b",
        r"\bcannot answer\b",
        r"\bdon't have information\b"
    ]

    for pattern in refusal_patterns:

        if re.search(pattern, candidate_text):

            errors.append(
                "Unexpected refusal statement."
            )

    # Strict factual preservation
    # Only accept complete verified statements,
    # optionally preceded by a location introduction.

    verified_bullets = normalize_text(
        "\n".join(
            f"- {statement}"
            for statement in statements
        )
    )

    allowed_answers = {
        verified_text,
        verified_bullets
    }

    introduction = normalize_text(
        f"Based on the warehouse data for {location}:"
    )

    allowed_answers.update({
        f"{introduction} {verified_text}",
        f"{introduction} {verified_bullets}"
    })

    if candidate_text not in allowed_answers:

        errors.append(
            "Candidate requires semantic verification "
            "beyond the current validation policy."
        )

    return {
        "valid": not errors,
        "errors": errors
    }