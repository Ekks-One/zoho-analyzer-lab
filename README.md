# Ticket Intelligence

An AI-powered IT troubleshooting assistant designed to leverage historical support tickets and provide context-aware, evidence-backed troubleshooting recommendations.

## Overview

IT support technicians frequently encounter problems that have already been investigated or resolved in previous support tickets. Manually searching through thousands of historical incidents can be inefficient, especially when tickets describe similar problems using different terminology.

Ticket Intelligence aims to streamline this process by automatically analyzing an active support ticket, retrieving relevant historical incidents, and recommending actionable troubleshooting steps based on previous findings.

Zoho Desk serves as the intended source of truth, while the application operates as an independent troubleshooting intelligence layer.

## Objectives

- Reduce time spent manually searching historical support tickets.
- Identify similar incidents based on technical context rather than keyword matching alone.
- Leverage previously successful troubleshooting methods.
- Recognize unsuccessful or already attempted troubleshooting steps.
- Provide actionable recommendations supported by historical evidence.
- Minimize manual prompting and context gathering.

## Application Workflow

1. Receive or select an active support ticket.
2. Extract relevant technical context.
3. Search the historical ticket backlog.
4. Retrieve and rank the most relevant incidents.
5. Analyze historical troubleshooting attempts and resolutions.
6. Optionally cross-reference findings with external technical documentation.
7. Present up to five actionable troubleshooting recommendations with supporting evidence.

## Current Features

- JSON-based ticket data ingestion.
- Ticket retrieval and status filtering.
- Nested ticket context extraction.
- Text tokenization and stop-word removal.
- Keyword-based relevance scoring.
- Historical ticket searching and ranking.
- Ticket-to-ticket similarity comparison.
- Configurable result limits.
- Automatic exclusion of the selected ticket from its own search results.

## Technology Stack

| Technology | Purpose | Status |
|---|---|---|
| Python | Backend development | Implemented |
| JSON | Synthetic ticket dataset | Implemented |
| scikit-learn | Weighted keyword retrieval | Planned |
| Sentence Transformers | Semantic similarity | Planned |
| Large Language Models | Evidence-backed recommendations | Planned |
| PySide6 | Desktop interface | Planned integration |
| Zoho Desk API | Live ticket retrieval | Planned |

## Development Roadmap

### Phase 1 — Information Retrieval

- [x] Load and process historical ticket data
- [x] Implement ticket retrieval and filtering
- [x] Implement text preprocessing
- [x] Develop baseline keyword relevance scoring
- [x] Implement search result ranking
- [x] Evaluate baseline search performance
- [x] Implement ticket-to-ticket comparison
- [ ] Validate ticket-to-ticket retrieval
- [ ] Implement semantic similarity
- [ ] Develop hybrid retrieval and contextual reranking
- [ ] Evaluate retrieval accuracy

### Phase 2 — Troubleshooting Intelligence

- [ ] Extract historical troubleshooting evidence
- [ ] Identify successful and unsuccessful troubleshooting attempts
- [ ] Recognize previously attempted steps in active tickets
- [ ] Consolidate duplicate solutions
- [ ] Generate evidence-backed recommendations
- [ ] Rank up to five actionable solutions

### Phase 3 — External Research

- [ ] Generate sanitized technical search queries
- [ ] Retrieve relevant technical documentation
- [ ] Cross-reference historical solutions with external sources
- [ ] Integrate internal and external evidence

### Phase 4 — Application Integration

- [ ] Integrate desktop interface
- [ ] Implement authorized Zoho Desk API integration
- [ ] Develop ticket synchronization and indexing
- [ ] Implement data security and access controls
- [ ] Evaluate real-world workflow improvements

## Project Structure

```text
ticket-intelligence/
├── main.py
├── tickets.json
├── README.md
└── .gitignore
```

## Getting Started

### Prerequisites

- Python 3.10 or newer
- Git

### Installation

Clone the repository and navigate to the project directory.

```bash
git clone <repository-url>
cd ticket-intelligence
```

Run the current prototype:

```bash
python main.py
```

The current implementation uses Python's standard library and does not require external dependencies.

## Example Usage

Retrieve historical tickets using a search query:

```python
tickets = load_tickets("tickets.json")

results = search_tickets(tickets, "Microsoft 365")
ranked_results = rank_tickets(results)
```

Retrieve similar historical incidents using an existing ticket:

```python
current_ticket = tickets[0]

results = find_similar_tickets(
    tickets,
    current_ticket,
    limit=5
)

for result in results:
    print(result["Score"], result["Ticket"]["subject"])
```

## Evaluation

The project maintains a baseline keyword retrieval implementation to measure improvements introduced by more advanced retrieval techniques.

Future evaluation will focus on:

- Top-K retrieval relevance
- Semantic similarity accuracy
- False positives and false negatives
- Historical evidence accuracy
- Recommendation quality
- Troubleshooting efficiency
- Search performance and scalability

## Data Privacy

Development currently uses synthetic support ticket data.

Live ticket integration will require appropriate authorization, secure credential management, and safeguards to protect confidential client information.

Zoho Desk will remain the source of truth. The application is intended to provide supplementary analysis and recommendations rather than replace or modify the ticketing platform.

## Project Motivation

This project was inspired by practical IT support workflows and the challenges of retrieving useful troubleshooting knowledge from large historical ticket repositories.

The goal is to bridge traditional IT service management with modern information retrieval, natural language processing, and artificial intelligence to improve technician efficiency and knowledge accessibility.

## Project Status

## Retrieval Evaluation

Three retrieval algorithms were implemented and evaluated to determine
their effectiveness in identifying relevant historical IT support tickets.

### Search Methods

- **Keyword Search:** Counts overlapping unique tokens after tokenization
  and stop word removal.
- **BM25 Search:** Uses BM25S with stemming, term frequency weighting,
  inverse document frequency, and document length normalization.
- **Semantic Search:** Uses Sentence Transformers (`all-MiniLM-L6-v2`)
  and cosine similarity to identify contextually related tickets.

### Testing Methodology

- 25 synthetic IT support tickets representing common MSP workflows.
- Each ticket was individually used as a search query.
- All three algorithms compared the subject and description fields.
- The current ticket was excluded from its own search results.
- Each algorithm returned up to five relevant historical tickets.
- A total of 375 retrieved results were examined.

### Results

| Capability | Keyword | BM25 | Semantic |
|---|---|---|---|
| Exact keyword matching | Moderate | Strong | Moderate |
| Contextual similarity | Weak | Weak | Strong |
| Differently worded symptoms | Weak | Moderate | Strong |
| Technical relevance | Weak | Moderate | Moderate |

These assessments are qualitative observations rather than formally
validated accuracy measurements.

### Retrieval Overlap

| Search Methods | Average Top-5 Overlap |
|---|---:|
| Keyword and BM25 | 55.2% |
| Keyword and Semantic | 39.2% |
| BM25 and Semantic | 56.8% |

BM25 and semantic search agreed on the highest-ranked result in only
7 of the 25 test queries, suggesting that both methods provide
complementary retrieval capabilities.

### Key Findings

- Semantic search generally performed better at identifying related
  symptoms expressed using different terminology.
- BM25 improved upon basic keyword matching in several cases and
  retrieved potentially relevant technical incidents missed by
  semantic search.
- All three algorithms occasionally returned unrelated tickets due
  to overlapping terminology or misleading problem descriptions.
- Preliminary hybrid ranking experiments showed that agreement
  between retrieval algorithms does not necessarily guarantee
  higher relevance.
- Returning a fixed number of results can introduce irrelevant
  historical tickets when insufficient useful matches exist.

### Limitations

- Testing currently relies on a small, synthetic dataset.
- Results have not been validated against production ticket data.
- Relevance assessments are qualitative and have not yet been measured
  using a formally labeled evaluation dataset.
- Retrieval currently considers only ticket subjects and descriptions,
  leaving conversations, technician notes, and resolutions unexplored.

### Next Steps

- Implement and evaluate Reciprocal Rank Fusion (RRF).
- Investigate contextual reranking.
- Incorporate technician notes, conversations, and resolution history.
- Introduce relevance filtering to avoid returning unrelated tickets.
- Evaluate retrieval performance using authorized historical ticket data.
- Generate evidence-based troubleshooting recommendations.
