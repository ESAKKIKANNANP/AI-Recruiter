# AI-Powered Semantic Candidate Ranking System

## Executive Summary

The modern recruitment landscape requires moving beyond brittle, keyword-based Applicant Tracking Systems (ATS). This document outlines the architecture and implementation of a production-grade AI-native recruitment intelligence platform. By leveraging Large Language Models (LLMs) for semantic understanding and dense vector embeddings for retrieval, this system matches candidates to job descriptions based on deep semantic intent, skills compatibility, and career trajectory rather than exact keyword matches.

The system is designed to seamlessly scale to over 10 million candidate profiles. It features a hybrid ranking engine that mathematically balances semantic similarity with structured features (e.g., experience, education, behavioral signals). Crucially, the platform employs explainable AI (XAI) techniques to generate transparent, evidence-based justifications for every candidate recommendation, empowering recruiters with actionable insights and minimizing AI hallucinations.

---

## Complete System Architecture

### Components & Microservices
1. **API Gateway (FastAPI)**: Serves RESTful endpoints, handles authentication, rate limiting, and request routing.
2. **Ingestion Service**: Asynchronously processes uploaded resumes and Job Descriptions (JDs).
3. **AI Understanding Service**: Utilizes LLMs to extract structured JSON (skills, experience, intent) from raw text.
4. **Embedding Service**: Generates dense vector representations using models like `BGE-m3` or `Instructor-XL`.
5. **Vector Search Engine (FAISS)**: Performs highly optimized approximate nearest neighbor (ANN) similarity search.
6. **Hybrid Ranking Engine**: Fuses vector similarity scores with structured candidate data to produce a final ranked list.
7. **Explainability Service**: Generates human-readable rationales for top-ranked candidates.

### Databases & Storage
- **PostgreSQL**: Stores structured candidate profiles, job metadata, behavioral signals, and application history.
- **FAISS / Milvus**: Vector database for storing and querying 768/1024-dimensional embeddings.
- **Redis**: Caches frequent queries, session data, and serves as a message broker for Celery.
- **Amazon S3 / GCS**: Object storage for raw resumes (PDF/DOCX) and JDs.

### Deployment Architecture
- **Containerization**: Docker for local development, Kubernetes (EKS/GKE) for production orchestration.
- **Compute**: CPU-optimized instances for API servers; GPU instances (e.g., NVIDIA T4/A10G) for the Embedding and Explainability services.
- **Asynchronous Queues**: Celery + Redis for background processing of document ingestion.

---

## End-to-End Data Flow

1. **Upload**: Recruiter uploads a JD (DOCX) via the API Gateway.
2. **Parsing**: The Ingestion Service extracts raw text from the DOCX.
3. **Understanding**: The AI Understanding Service (LLM) extracts structured required skills, intent, and seniority.
4. **Embedding**: The JD text and extracted skills are converted into a dense vector by the Embedding Service.
5. **Vector Search**: The JD vector is queried against the FAISS index to retrieve the Top-K (e.g., K=1000) semantically similar candidates.
6. **Data Hydration**: Structured data (experience, behavioral signals) for the Top-K candidates is pulled from PostgreSQL.
7. **Hybrid Ranking**: The Hybrid Ranking Engine calculates a final score combining semantic similarity, behavioral signals, and structured matches.
8. **Explainability**: The top 50 candidates are sent to the Explainability Service to generate natural language justifications.
9. **Delivery**: The final ranked shortlist, complete with scores and explanations, is returned to the recruiter dashboard.

---

## AI Pipeline

### 1. Document Parsing & Text Cleaning
- **Resumes/JDs**: Text extracted using libraries like `pdfplumber` or `python-docx`.
- **Cleaning**: Removal of PII (using standard NER), normalization of whitespace, lowercasing, and removal of special characters.

### 2. LLM Job Understanding
- Prompt engineering is used to instruct an LLM (e.g., GPT-4o-mini or Claude 3.5 Haiku) to extract structured JSON from the JD.
- Extracted fields: `required_skills`, `preferred_skills`, `years_experience`, `industry`, `domain`, `semantic_intent`.

### 3. Embedding Generation
- **Model**: `BAAI/bge-large-en-v1.5` or `hkunlp/instructor-xl`.
- **Chunking**: Profiles are chunked intelligently (e.g., summary, experience blocks). We use mean pooling over tokens to generate a single 1024-dimensional vector per candidate.
- **Normalization**: Vectors are L2 normalized to allow dot-product similarity to equal cosine similarity, optimizing FAISS.

### 4. Vector Search (Retrieval)
- **FAISS Index**: `IndexIVFPQ` (Inverted File with Product Quantization) for scalability, or `HNSW` for ultra-low latency on smaller datasets (<1M).
- Retrieves a broad Top-K recall set.

### 5. Hybrid Re-ranking
- Combines semantic scores with deterministic scores (e.g., exact skill matches) and behavioral signals.

### 6. Explainability
- Takes the JD constraints and the Candidate profile to generate a concise summary of *why* they match, referencing specific features.

---

## ASCII System Architecture Diagram

```text
       [ Recruiter UI ]
              │ (REST/JSON)
              ▼
    ┌────────────────────┐
    │    API Gateway     │ (FastAPI, Rate Limiting, Auth)
    └─────────┬──────────┘
              │
      ┌───────┴───────┐
      │               │
      ▼               ▼
┌───────────┐   ┌────────────┐
│ Ingestion │   │ Search API │
│ Service   │   │ & Ranker   │
└─────┬─────┘   └─────┬──────┘
      │               │
      ▼               ▼
┌───────────┐   ┌────────────┐
│   Redis   │   │   Hybrid   │◄──────┐
│   Queue   │   │   Engine   │       │
└─────┬─────┘   └─────┬──────┘       │
      │               │              │
      ▼               ▼              │
┌───────────┐   ┌────────────┐   ┌───┴────────┐
│Celery Wrkr│   │   FAISS    │   │ PostgreSQL │
│ (Parsing) │   │ Vector DB  │   │ (Profiles &│
└─────┬─────┘   └────────────┘   │  Signals)  │
      │               ▲              └───▲────────┘
      │               │                  │
      ▼               │                  │
┌───────────┐         │                  │
│ AI/Embed  │─────────┘                  │
│ Service   │────────────────────────────┘
└───────────┘
```

---

## AI Decision Flow Diagram

```text
Upload JD
   │
   ▼
[LLM] Extract Structured Schema (Skills, Seniority)
   │
   ▼
[BGE Model] Generate JD Vector (L2 Normalized)
   │
   ▼
[FAISS] Retrieve Top 1000 Candidates (Cosine Similarity)
   │
   ▼
[PostgreSQL] Fetch Structured Profiles & Behavioral Signals
   │
   ▼
[Ranker] Apply Scoring Equation (Semantic + Behavioral + Structured)
   │
   ▼
[Sort] Top 50 Candidates
   │
   ▼
[LLM] Generate Explanations (Evidence-based)
   │
   ▼
[API] Return Final Ranked List to UI
```

---

## GitHub Folder Structure

```text
ai_recruiter/
├── docs/
│   └── SYSTEM_DESIGN.md
├── src/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── routes.py
│   │   └── schemas.py
│   ├── preprocessing/
│   │   ├── __init__.py
│   │   ├── parser.py
│   │   └── cleaner.py
│   ├── embedding/
│   │   ├── __init__.py
│   │   └── generator.py
│   ├── retrieval/
│   │   ├── __init__.py
│   │   └── faiss_index.py
│   ├── ranking/
│   │   ├── __init__.py
│   │   └── hybrid_ranker.py
│   ├── explainability/
│   │   ├── __init__.py
│   │   └── generator.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py
│   └── utils/
│       ├── __init__.py
│       ├── logger.py
│       └── db.py
├── tests/
│   ├── test_api.py
│   ├── test_ranking.py
│   └── test_retrieval.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## Database Design

### ER Diagram

```text
[Candidate] 1 ─────── * [Experience]
    │
    1
    │
    *
[Education]

[Candidate] 1 ─────── 1 [BehavioralSignals]
[Candidate] 1 ─────── * [Skills]
```

### Tables & Relationships

**Candidate**
- `candidate_id` (UUID, Primary Key)
- `first_name`, `last_name`, `email`
- `location`, `salary_expectation`, `notice_period`
- `resume_s3_url`, `linkedin_url`

**BehavioralSignals**
- `candidate_id` (UUID, Foreign Key)
- `recruiter_engagement_score` (Float)
- `response_rate` (Float)
- `activity_score` (Float)
- `profile_completeness` (Float)

**CandidateVector** (If using pgvector, otherwise managed in FAISS)
- `candidate_id` (UUID)
- `embedding` (VECTOR(1024))

### Indexing Strategy
- B-Tree index on `candidate_id` and `email`.
- GIN index on structured JSON fields (e.g., skills array) for fast filtering before vector search.
- FAISS `IndexIVFPQ` for highly scalable vector indexing in memory.

---

## REST API Design

### POST `/upload-job`
Uploads a JD and begins asynchronous processing.
```json
// Request
{
  "job_text": "Looking for a Senior Python Engineer with ML experience...",
  "hiring_manager_id": "hm_123"
}

// Response
{
  "job_id": "jd_888",
  "status": "processing"
}
```

### GET `/search`
Retrieves a ranked list of candidates for a specific job.
```json
// Request
GET /search?job_id=jd_888&top_k=50

// Response
{
  "results": [
    {
      "candidate_id": "c_456",
      "rank": 1,
      "final_score": 0.89,
      "explanation": "Matches 9/10 required skills. Has 5 years of Python/ML experience."
    }
  ]
}
```

### GET `/health`
```json
{
  "status": "healthy",
  "services": {
    "db": "up",
    "faiss": "up"
  }
}
```

---

## Feature Engineering & Scoring Equation

The Hybrid Ranking Engine combines continuous semantic similarities with discrete/structured features.

### Mathematical Equation

$$
\text{Final Score} = \sum_{i=1}^{n} w_i \times \text{Feature}_i
$$

$$
\text{Score} = 
0.40 \cdot S_{semantic} + 
0.15 \cdot S_{skills} + 
0.10 \cdot S_{experience} + 
0.10 \cdot S_{projects} + 
0.05 \cdot S_{edu} + 
0.05 \cdot S_{career\_growth} + 
0.05 \cdot S_{behavioral} + 
0.05 \cdot S_{recruiter\_signals} + 
0.05 \cdot S_{availability}
$$

### Feature Breakdown
1. **$S_{semantic}$**: Cosine similarity between JD embedding and Candidate embedding. Weighted highest (40%) to ensure core contextual alignment.
2. **$S_{skills}$**: Jaccard similarity between JD extracted required skills and Candidate skills. (15%)
3. **$S_{experience}$**: Min(1.0, Candidate Years / Required Years). (10%)
4. **$S_{projects}$**: Semantic similarity between specific candidate projects and JD responsibilities. (10%)
5. **$S_{behavioral}$ & $S_{recruiter\_signals}$**: Normalized scores [0,1] derived from platform activity (response rates, login frequency). Highly predictive of hiring probability. (10% combined)
6. **$S_{availability}$**: Boolean/Decay function based on notice period vs required start date. (5%)

*Alternative Strategy*: Dynamic weighting using a Learning-to-Rank (LambdaMART or XGBoost) model based on historical hiring outcomes, replacing static linear weights.

---

## Retrieval Pipeline

1. **Preprocessing**: Lowercase, remove stopwords, deduplicate skills.
2. **Chunking**: Treat the candidate profile as a single document (max 512-1024 tokens) to ensure the embedding model captures holistic context.
3. **Embedding Generation**: Pass through `BGE-m3`. Output is L2-normalized.
4. **FAISS Indexing**: Embeddings are added to an `IndexIVFFlat` or `IndexIVFPQ` index.
5. **Similarity Search**: For a given JD, query FAISS to return Top 1000 IDs based on inner product (which equals cosine similarity for normalized vectors).
6. **Reranking**: The Hybrid Engine computes the mathematical score for the Top 1000.
7. **Filtering**: Post-filter candidates based on hard constraints (e.g., Location = 'Remote', Requires Visa Sponsorship = False).

---

## Explainability Strategy

To prevent AI hallucinations and provide recruiter-friendly insights, we use a constrained LLM prompt with specific context injection (Evidence Extraction).

Instead of asking "Why is this candidate good?", we ask the LLM:
> "Given the Candidate's structured profile (Experience: X, Skills: Y) and the Job Description (Z), generate a 3-bullet point summary explaining the match. Only reference facts present in the Candidate profile."

**Techniques**:
- **Feature Attribution**: Show the raw scores ($S_{semantic}$, $S_{skills}$) as progress bars in the UI.
- **Evidence Extraction**: Highlight exact sentences in the resume that triggered the high semantic match.
- **SHAP/LIME**: If transitioning to a Learning-to-Rank tree model, SHAP values can be extracted to mathematically prove which feature boosted the candidate's rank.

---

## Scalability

Designing for 10M+ candidates:
- **Distributed Indexing**: FAISS scales well to 10M on a single GPU/High-RAM instance (using IVF-PQ). For >10M, switch to Milvus or Qdrant for distributed vector search across clusters.
- **Batching**: Document embedding occurs in asynchronous batches via Celery.
- **Caching**: Redis caches the JD embeddings and frequent queries.
- **Database Sharding**: PostgreSQL can be sharded by `location` or `industry` if structured queries become a bottleneck.

---

## Security

- **PII Protection**: Use NER (e.g., Microsoft Presidio) to mask names/emails during the embedding phase to prevent data leakage in vector spaces.
- **Encryption**: TLS 1.3 for data in transit; AES-256 for data at rest (S3, PostgreSQL).
- **Compliance**: GDPR/CCPA compliance requires implementing a "Right to be Forgotten" endpoint that deletes the candidate from PostgreSQL and removes their vector from FAISS.
- **Prompt Injection**: LLM inputs (JDs) are strictly validated and wrapped in rigid XML delimiters to prevent instruction override.

---

## Performance Optimization

- **Quantization**: Use `int8` or `float16` quantization for embedding models to reduce GPU VRAM usage by 50% without significant loss of accuracy.
- **Batch Inference**: Process vectors in batches of 32/64 during initial index builds to maximize GPU utilization.
- **Vector Compression**: Use FAISS Product Quantization (PQ) to compress 1024-dimensional float32 vectors down to a fraction of their size, allowing 10M vectors to fit entirely in memory.
- **Async APIs**: FastAPI utilizes `asyncio` for non-blocking I/O when communicating with PostgreSQL and Redis.

---

## Trade-off Analysis

| Component | Choice 1 | Choice 2 | Recommendation & Rationale |
| :--- | :--- | :--- | :--- |
| **Vector DB** | FAISS | Pinecone / Milvus | **FAISS** for <1M candidates (lowest latency, self-hosted, cheap). **Milvus** for 10M+ (distributed, cloud-native). |
| **Retrieval Architecture** | Bi-Encoder | Cross-Encoder | **Bi-Encoder** for initial retrieval (pre-computable embeddings, highly scalable). Use a Cross-Encoder only for top-100 re-ranking if latency permits. |
| **Search Paradigm** | Dense Retrieval | Hybrid (BM25 + Dense) | **Hybrid Search**. Dense captures semantics, but BM25 is strictly necessary for exact matching of niche acronyms (e.g., "Kubernetes", "HIPAA"). |
| **Inference** | CPU | GPU | **GPU** for embedding generation (T4 or A10G). **CPU** for FAISS search (highly optimized AVX2/AVX-512 instructions make CPU search extremely fast for <10M vectors). |

---

## Future Roadmap

1. **Multilingual Recruitment**: Upgrade embedding models to Multilingual BGE to seamlessly match Spanish resumes to English JDs.
2. **Human-in-the-Loop & Reinforcement Learning**: Implement RLHF (Reinforcement Learning from Human Feedback). When recruiters reject a top-ranked candidate, capture that signal to adjust feature weights.
3. **Agentic AI Recruiter**: Autonomous agents that automatically email high-ranking candidates to check availability.
4. **Knowledge Graph Integration**: Map relationships between obscure skills (e.g., understanding that "PyTorch" is a child node of "Deep Learning") to enrich candidate profiles before embedding.

---
*(Note: Production code, configuration, and README files have been generated in the workspace directory).*
