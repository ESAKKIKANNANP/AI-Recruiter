# AI-Powered Semantic Candidate Ranking System

## Overview
A production-ready AI-native recruitment intelligence platform capable of semantically understanding job descriptions and ranking candidates using modern AI retrieval techniques instead of traditional keyword matching.

## Features
- **Semantic Understanding**: Uses LLMs and NLP to extract structured intent from raw Resumes and Job Descriptions.
- **Dense Vector Search**: Powered by FAISS and Instructor-XL/BGE embeddings to match semantic intent beyond exact keywords.
- **Hybrid Ranking**: A sophisticated math-based ranking engine combining semantic similarity, behavioral signals, and structured data.
- **Explainable AI (XAI)**: Generates human-readable, evidence-based rationales for candidate rankings to minimize bias and hallucinations.
- **Highly Scalable**: Designed to handle 10M+ candidates with asynchronous ingestion and clustered vector databases.

## Architecture
See `docs/SYSTEM_DESIGN.md` for the complete system architecture, data flow diagrams, ER diagrams, and scaling strategies.

## Folder Structure
```
ai_recruiter/
├── docs/               # System architecture and design docs
├── src/
│   ├── api/            # FastAPI application
│   ├── embedding/      # Dense embedding generators
│   ├── explainability/ # LLM explainability module
│   ├── preprocessing/  # Document parsers and cleaners
│   ├── ranking/        # Hybrid ranking engine
│   ├── retrieval/      # FAISS vector search
│   ├── config/         # Environment configurations
│   └── utils/          # Logging, DB utils
├── tests/              # Unit and integration tests
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Installation

### Local Development (Python 3.10+)
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Docker
```bash
docker-compose up -d --build
```

## Usage

Start the API:
```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

## Example API Workflow

1. **Upload a Job**
```bash
curl -X POST "http://localhost:8000/upload-job" -H "Content-Type: application/json" -d '{"job_text": "Senior ML Engineer wanted", "hiring_manager_id": "user_1"}'
```

2. **Search Candidates**
```bash
curl -X GET "http://localhost:8000/search?job_id=jd_123&top_k=50"
```

## Testing
Run the evaluation suite:
```bash
pytest tests/
```

## Contributing
Please refer to the internal engineering wiki for PR guidelines.

## License
Proprietary - Internal Use Only.
