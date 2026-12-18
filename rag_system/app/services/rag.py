from app.services.answer_generator import (
    generate_grounded_answer
)
from app.services.question_parser import parse_question
from app.services.retrieval import retrieve_documents
from app.services.analytics import calculate_results


def process_question(question: str) -> dict:

    intent = parse_question(question)

    if not intent.in_scope:
        return {
            "status": "unsupported",
            "message": (
                "I can only answer supported questions "
                "about historical warehouse weather data."
            )
        }

    if intent.year is None:
        return {
            "status": "clarification_required",
            "message": "Please specify a year."
        }

    if intent.operation == "value" and len(intent.quarters) != 1:
        return {
            "status": "clarification_required",
            "message": "Please specify one quarter."
        }

    if (
        intent.operation == "difference"
        and len(intent.quarters) != 2
    ):
        return {
            "status": "clarification_required",
            "message": "Please specify two quarters."
        }

    requested_quarters = (
        intent.quarters or [1, 2, 3, 4]
    )

    documents = []

    for quarter in requested_quarters:

        matches = retrieve_documents(
            question=question,
            limit=1,
            filters={
                "location": "Rochester",
                "year": intent.year,
                "quarter": quarter
            }
        )

        if not matches:
            return {
                "status": "no_data",
                "message": (
                    f"No data available for "
                    f"Q{quarter} of {intent.year}."
                )
            }

        document = matches[0]
        payload = document["payload"]

        if (
            payload["year"] != intent.year
            or payload["quarter"] != quarter
            or payload["location"] != "Rochester"
        ):
            return {
                "status": "retrieval_error",
                "message": "Retrieved record failed validation."
            }

        documents.append(document)

    try:
        results = calculate_results(
            intent=intent,
            documents=documents
        )

    except ValueError as error:
        return {
            "status": "unsupported",
            "message": str(error)
        }

    return {
        "status": "success",
        "location": "Rochester",
        "year": intent.year,
        "operation": intent.operation,
        "results": results,
        "sources": [
            {
                "record_id": document["id"],
                "text": document["payload"]["text"],
                "is_synthetic": document["payload"]["is_synthetic"]
            }
            for document in documents
        ]
    }

def ask_question(question: str) -> dict:

    result = process_question(question)

    answer = generate_grounded_answer(
        question=question,
        data=result
    )

    return {
        "question": question,
        "answer": answer,
        **result
    }