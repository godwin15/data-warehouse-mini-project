import logging

from app.services.rag import ask_question


logging.basicConfig(level=logging.INFO)


questions = [
    "What was the average temperature in Q1 of 2025?",

    "Compare temperature and humidity between "
    "Q1 and Q3 of 2025.",

    "Which quarter recorded the highest "
    "temperature in 2025?",

    "What was the total precipitation in 2025?",

    "How did humidity evolve throughout 2025?",

    "Which quarter experienced the least "
    "rainfall in 2024?",

    "What was the annual average humidity in 2024?",

    "What was the temperature in Q1 of 2023?",

    "Give me a recipe for chocolate pancakes."
]


for index, question in enumerate(
    questions,
    start=1
):

    print("\n" + "=" * 70)

    print(f"TEST {index}")
    print(f"QUESTION: {question}")

    try:

        result = ask_question(question)

        print(f"STATUS: {result['status']}")

        print("\nFINAL ANSWER:")

        print(result["answer"])

    except Exception as error:

        print(f"ERROR: {error}")