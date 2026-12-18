
# Data Warehouse RAG System

## Overview

A backend Retrieval-Augmented Generation (RAG) system that enables users to ask natural language questions about structured data stored in a data warehouse.

The system extracts warehouse records, transforms them into text documents, generates vector embeddings, and stores them in Qdrant. It uses a locally hosted large language model through Ollama to interpret questions and generate grounded responses.

This project implements Stage 6 of the Data Warehouse Mini Project.

A synthetic weather dataset is used for demonstration and testing while access to the prerequisite data warehouse from Stages 3–5 remains pending.

## Features

- Structured data extraction from PostgreSQL.
- Document transformation and vector embedding generation.
- Vector storage and semantic retrieval using Qdrant.
- Local LLM integration through Ollama.
- Natural language question interpretation.
- Grounded answers with supporting data sources.
- Deterministic numerical calculations.
- Answer validation and automatic fallback.
- Out-of-scope question handling.
- Twice-daily automated embedding jobs.
- On-demand embedding execution.
- Job status monitoring and concurrency protection.
- REST API built with FastAPI.

## System Architecture

### Embedding Pipeline

```mermaid
flowchart LR
    A[PostgreSQL Warehouse] --> B[Data Extraction]
    B --> C[Document Transformation]
    C --> D[Ollama Embedding Model]
    D --> E[Qdrant Vector Database]
```

### Question-Answering Pipeline

```mermaid
flowchart TD
    A[User Question] --> B[FastAPI]
    B --> C[Scope Guardrails]
    C --> D{Supported Question?}
    D -->|No| E[Unsupported Response]
    D -->|Yes| F[LLM and Rule-Based Interpretation]
    F --> G[Query Embedding]
    G --> H[Qdrant Retrieval]
    H --> I[Deterministic Calculations]
    I --> J[LLM Answer Generation]
    J --> K[Answer Validation]
    K -->|Valid| L[Grounded Answer]
    K -->|Invalid| M[Deterministic Fallback]
    M --> L
    L --> N[API Response with Sources]
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Backend development |
| FastAPI | REST API |
| PostgreSQL | Structured data warehouse |
| Qdrant | Vector database |
| Ollama | Local model serving |
| Llama 3.2 3B | Question interpretation and answer generation |
| Nomic Embed Text | Vector embedding generation |
| SQLAlchemy | Database connectivity |
| APScheduler | Automated embedding scheduling |
| Docker Compose | Infrastructure management |
| Pydantic | Configuration and schema validation |
| Pytest | Automated testing |

## Project Structure

```text
rag_system/
├── app/
│   ├── core/
│   │   └── config.py
│   ├── jobs/
│   │   ├── embedding_job.py
│   │   ├── job_manager.py
│   │   └── scheduler.py
│   ├── schemas/
│   │   ├── answers.py
│   │   ├── interpretation.py
│   │   └── requests.py
│   ├── services/
│   │   ├── analytics.py
│   │   ├── answer_generator.py
│   │   ├── answer_validator.py
│   │   ├── embeddings.py
│   │   ├── generation.py
│   │   ├── guardrails.py
│   │   ├── health.py
│   │   ├── interpretation.py
│   │   ├── llm.py
│   │   ├── question_parser.py
│   │   ├── rag.py
│   │   ├── retrieval.py
│   │   ├── transformer.py
│   │   ├── vector_store.py
│   │   └── warehouse.py
│   └── main.py
├── database/
│   └── init.sql
├── tests/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.12
- Docker and Docker Compose
- Ollama
- Git

### 1. Configure the Python Environment

From the `rag_system` directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
```

Update the environment variables as necessary before starting the services.

### 3. Start PostgreSQL and Qdrant

```bash
docker compose up -d
docker compose ps
```

### 4. Initialize the Demonstration Warehouse

```bash
docker exec -i rag_postgres \
  psql -v ON_ERROR_STOP=1 \
  -U rag_user \
  -d weather_warehouse \
  < database/init.sql
```

Adjust the database name and username if the default configuration has been changed.

The demonstration warehouse contains eight synthetic quarterly weather records for Rochester covering 2024 and 2025.

### 5. Configure Ollama

Ensure the Ollama service is running.

Download the required models:

```bash
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

Verify model availability:

```bash
ollama list
```

### 6. Start the FastAPI Application

```bash
python -m uvicorn app.main:app --port 8000
```

The application is available at:

- API: http://localhost:8000
- Swagger documentation: http://localhost:8000/docs
- Qdrant dashboard: http://localhost:6333/dashboard

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Infrastructure health check |
| POST | `/ask` | Submit a natural language question |
| POST | `/embed` | Trigger an embedding job |
| GET | `/embedding/status` | Retrieve scheduler and job status |

### Generate Embeddings

Run this endpoint before submitting the first question:

```bash
curl -X POST http://localhost:8000/embed
```

Example response:

```json
{
  "status": "success",
  "records_processed": 8,
  "documents_indexed": 8,
  "total_documents": 8,
  "duration_seconds": 0.94
}
```

Execution time varies depending on hardware and model availability.

### Ask a Question

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"Compare temperature and humidity between Q1 and Q3 of 2025."}'
```

Example answer:

> Based on the warehouse data for Rochester, average temperature increased by 16°C, from 12°C to 28°C. Average humidity decreased by 20 percentage points, from 65% to 45%.

The actual API response includes structured calculation results, supporting source records, and a synthetic data disclaimer.

### Out-of-Scope Questions

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"Give me a recipe for chocolate pancakes."}'
```

Expected response:

```json
{
  "question": "Give me a recipe for chocolate pancakes.",
  "answer": "I can only answer supported questions about historical warehouse weather data.",
  "status": "unsupported",
  "message": "I can only answer supported questions about historical warehouse weather data."
}
```

## Automated Embedding Schedule

The embedding job is configured to execute twice daily:

- 7:00 AM Eastern Time
- 7:00 PM Eastern Time

The schedule is configurable through environment variables:

```env
SCHEDULER_ENABLED=true
SCHEDULER_TIMEZONE=America/New_York
EMBEDDING_SCHEDULE_HOURS=7,19
```

The scheduler starts automatically with the FastAPI application.

Manual and scheduled embedding jobs share concurrency protection to prevent overlapping executions within the same application process.

Monitor execution status:

```bash
curl http://localhost:8000/embedding/status
```

## Testing

Ensure the infrastructure is running and the demonstration database has been initialized.

Execute the test suite:

```bash
python -m pytest tests/ -v
```

### Verified Results

| Test | Result |
|---|---|
| Automated and integration tests | 19/19 passed |
| Infrastructure health check | Passed |
| Manual embedding execution | Passed |
| Scheduled execution test | Passed |
| Semantic retrieval | Passed |
| Numerical calculations | Passed |
| Answer validation and fallback | Passed |
| Out-of-scope question rejection | Passed |
| Concurrent execution protection | Passed |
| End-to-end API verification | Passed |

## Guardrails and Answer Reliability

The system combines LLM-based question interpretation with rule-based validation, metadata-filtered retrieval, deterministic calculations, and answer validation.

Generated answers are checked against verified statements derived from retrieved warehouse records. If an answer fails validation, the system returns a deterministic response based on those statements.

This approach reduces unsupported numerical claims but does not guarantee the elimination of all hallucinations or interpretation errors.

## Known Limitations

- The current implementation uses synthetic weather data because the actual warehouse from Stages 3–5 is unavailable.
- Question interpretation and analytical operations are specific to the demonstration schema.
- Geographic references outside Rochester are not comprehensively validated.
- Strict answer validation may reject factually correct LLM paraphrases.
- Deleted warehouse records are not automatically removed from Qdrant.
- Scheduled jobs require the application to remain running.
- Job status and concurrency protection are maintained within a single application process.

## Actual Data Warehouse Integration

Once the prerequisite warehouse becomes available, the warehouse adapter, document transformer, retrieval filters, question interpretation, and analytical operations will be adapted to its actual schema and business domain.

The existing embedding infrastructure, vector database integration, LLM interface, scheduling mechanism, and FastAPI framework provide the foundation for this integration.

## Project Status

The Stage 6 prototype has been implemented and functionally verified using synthetic demonstration data.

Integration and validation against the actual data warehouse remain pending.
