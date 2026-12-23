
# Ticket Intelligence

An experimental IT support knowledge retrieval system designed to help technicians identify relevant historical support tickets and leverage previous troubleshooting experience.

## Overview

IT support technicians frequently encounter technical issues that have already been investigated or resolved in previous support tickets. Finding these incidents manually can be inefficient, particularly when similar problems are described using different terminology.

Ticket Intelligence aims to bridge that gap by combining information retrieval, semantic similarity, and eventually AI-assisted troubleshooting recommendations.

Zoho Desk is the intended source of truth, while Ticket Intelligence operates as an independent, supplementary analysis layer.

## Current Capabilities

### Ticket Processing

- JSON-based ticket ingestion
- Ticket retrieval by ID
- Ticket status filtering and aggregation
- Extraction of ticket subjects, descriptions, conversations, and technician notes

### Information Retrieval

- Keyword-based relevance scoring
- BM25 retrieval with stemming and term weighting
- Semantic retrieval using sentence embeddings
- Ticket-to-ticket similarity comparison
- Ranked search results with configurable result limits
- Automatic exclusion of the query ticket from its own results

Current retrieval experiments use ticket subjects and descriptions.

### Zoho Desk Integration

- OAuth 2.0 authorization code exchange
- Refresh token authentication
- In-memory access token caching
- Expiration-aware token refresh
- Environment-based credential configuration

Live ticket retrieval and automated testing are currently in development.

## Technology Stack

| Technology | Purpose | |---|---|
| Python 3.12+ | Core application development |
| JSON | Synthetic ticket dataset |
| BM25S | Statistical information retrieval |
| PyStemmer | Text stemming |
| Sentence Transformers | Semantic embeddings |
| PyTorch | Similarity scoring and ranking |
| Requests | HTTP requests and OAuth integration |
| python-dotenv | Environment variable management |
| pytest | Automated testing |
| Zoho Desk API | Planned live ticket ingestion |

## Retrieval Methodology

Three retrieval approaches have been implemented to evaluate their effectiveness in identifying related IT support incidents.

### Keyword Search

Calculates relevance using overlapping unique tokens after tokenization and stop-word removal.

### BM25 Search

Uses term frequency, inverse document frequency, document length normalization, and stemming to identify relevant historical tickets.

### Semantic Search

Uses the `all-MiniLM-L6-v2` Sentence Transformer model and cosine similarity to identify tickets with related technical context, even when different terminology is used.

## Preliminary Evaluation

The retrieval algorithms were evaluated using a synthetic dataset representing common MSP support scenarios.

### Methodology

- 25 synthetic IT support tickets
- Each ticket independently used as a retrieval query
- Subject and description used for comparison
- Query ticket excluded from its own results
- Five results returned per algorithm for each query
- 375 total retrieved results

### Average Top-5 Retrieval Overlap

| Retrieval Methods | Average Overlap |
|---|---:|
| Keyword and BM25 | 55.2% |
| Keyword and Semantic | 39.2% |
| BM25 and Semantic | 56.8% |

BM25 and semantic search agreed on the highest-ranked result in 7 of the 25 queries.

### Observations

- Semantic retrieval demonstrated potential for identifying similar symptoms expressed using different terminology.
- BM25 improved upon basic keyword matching in several cases.
- Different retrieval methods surfaced complementary historical incidents.
- All approaches occasionally retrieved unrelated tickets.
- Returning a fixed number of results can introduce irrelevant matches when insufficient related incidents exist.

These observations are preliminary and qualitative. Retrieval overlap measures agreement between algorithms rather than retrieval accuracy.

Detailed experimental outputs are available in `search_results.txt`.

## Project Structure

```text
zoho-analyzer-lab/
├── search/
│   ├── __init__.py
│   ├── keyword_search.py
│   ├── bm25_search.py
│   ├── semantic_search.py
│   └── compare_search.py
├── tests/
│   ├── __init__.py
│   └── test_zoho_auth.py
├── zoho_auth.py
├── tickets.json
├── search_results.txt
├── README.md
└── .gitignore
```

## Getting Started

### Prerequisites

- Python 3.12 or newer
- Git

### Installation

```bash
git clone https://github.com/Ekks-One/zoho-analyzer-lab.git
cd zoho-analyzer-lab

python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install the current dependencies:

```bash
python -m pip install bm25s PyStemmer sentence-transformers torch requests python-dotenv pytest
```

### Example Usage

From the repository root, use the Python interpreter to retrieve similar tickets from the synthetic dataset:

```python
from search.keyword_search import load_tickets, find_similar_tickets

tickets = load_tickets("tickets.json")
current_ticket = tickets[0]

results = find_similar_tickets(
    tickets,
    current_ticket,
    limit=5
)

for result in results:
    print(result["Score"], result["Ticket"]["subject"])
```

### Zoho Authentication

Zoho integration requires authorized API credentials configured in a local `.env` file.

```env
ZOHO_CLIENT_ID=
ZOHO_CLIENT_SECRET=
ZOHO_ACCOUNTS_URL=
ZOHO_AUTH_CODE=
ZOHO_REFRESH_TOKEN=
```

Credentials must never be committed to version control.

With a valid refresh token and the required configuration, the authentication module can be tested using:

```bash
python zoho_auth.py
```

The search comparison runner and automated test suite are currently being refactored.

## Development Roadmap

### Phase 1 — Information Retrieval

- [x] Synthetic ticket ingestion
- [x] Ticket processing and text extraction
- [x] Keyword retrieval
- [x] BM25 retrieval
- [x] Semantic retrieval
- [x] Preliminary algorithm comparison
- [ ] Formally labeled relevance evaluation
- [ ] Hybrid retrieval using Reciprocal Rank Fusion
- [ ] Relevance filtering and contextual reranking

### Phase 2 — Zoho Desk Integration

- [x] OAuth authorization and token exchange
- [x] Refresh token implementation
- [x] Access token caching
- [ ] Automated authentication tests
- [ ] Live ticket retrieval
- [ ] Ticket data normalization
- [ ] Paginated historical ticket ingestion
- [ ] Incremental synchronization

### Phase 3 — Troubleshooting Intelligence

- [ ] Retrieve technician notes and conversation history
- [ ] Extract successful and unsuccessful troubleshooting attempts
- [ ] Identify steps already attempted in active tickets
- [ ] Generate evidence-backed troubleshooting recommendations
- [ ] Integrate internal documentation and SOPs
- [ ] Cross-reference authorized external technical documentation

### Phase 4 — Application Integration

- [ ] Persistent ticket storage and indexing
- [ ] Desktop interface integration
- [ ] Access controls and data security
- [ ] Real-world retrieval evaluation
- [ ] Technician workflow and usability testing

## Data Privacy

Development currently uses synthetic support tickets.

Production integration will require appropriate authorization, secure credential management, access controls, and safeguards for confidential client information.

Ticket Intelligence is intended to supplement Zoho Desk rather than replace it or modify its records.

## Project Motivation

This project is inspired by practical IT support workflows and the challenges of retrieving useful technical knowledge from historical support incidents.

The long-term goal is to transform previously documented troubleshooting experiences into an accessible internal knowledge resource that improves technician efficiency, reduces repeated investigations, and preserves institutional knowledge.

## Project Status

Active development — retrieval experimentation and Zoho Desk API integration.

<img width="648" height="587" alt="image" src="https://github.com/user-attachments/assets/9845b784-f847-4bbf-958c-dd84059eadb7" />

