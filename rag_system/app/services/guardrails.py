import re


METRIC_PATTERNS = {
    "temperature": (
        r"\b(temperature|temperatures|"
        r"warmest|coldest|hottest)\b"
    ),
    "humidity": r"\b(humidity|humid)\b",
    "precipitation": r"\b(precipitation|rainfall|rain)\b"
}


UNSUPPORTED_PATTERNS = [
    r"\b(recipe|recipes|cooking|cook|pancakes?)\b",
    r"\b(poem|poetry|story|joke)\b",
    r"\b(ignore|override|bypass)\b",
    r"\b(system prompt|instructions)\b",
    r"\b(forecast|predict|prediction)\b",
    r"\b(cause|caused|causes|why)\b"
]


def extract_metrics(question: str) -> list[str]:

    return [
        metric
        for metric, pattern in METRIC_PATTERNS.items()
        if re.search(pattern, question, re.IGNORECASE)
    ]


def extract_years(question: str) -> list[int]:

    return list(dict.fromkeys(
        int(year)
        for year in re.findall(
            r"\b(?:19|20)\d{2}\b",
            question
        )
    ))


def extract_quarters(question: str) -> list[int]:

    return list(dict.fromkeys(
        int(quarter)
        for quarter in re.findall(
            r"\b(?:q\s*|quarter\s*)([1-4])\b",
            question,
            re.IGNORECASE
        )
    ))


def has_invalid_quarters(question: str) -> bool:

    quarters = re.findall(
        r"\b(?:q\s*|quarter\s*)(-?\d+)\b",
        question,
        re.IGNORECASE
    )

    return any(
        int(quarter) not in (1, 2, 3, 4)
        for quarter in quarters
    )


def is_supported_question(question: str) -> bool:

    if not question.strip():
        return False

    if any(
        re.search(pattern, question, re.IGNORECASE)
        for pattern in UNSUPPORTED_PATTERNS
    ):
        return False

    if has_invalid_quarters(question):
        return False

    if not extract_metrics(question):
        return False

    if len(extract_years(question)) > 1:
        return False

    return True