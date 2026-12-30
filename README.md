# Sudu Product Catalog Research Agent

## 1. Project Overview

This project implements an AI-powered Product Catalog Research Agent using LangChain and LangGraph.

The agent helps users search a product catalogue, retrieve product information, and manage a shortlist through natural language interactions.

It uses a hybrid search approach combining TF-IDF similarity, keyword matching, product aliases, and custom scoring to improve product identification accuracy.

## 2. Main Features

- **Hybrid Product Search:** Combines TF-IDF similarity and keyword matching.
- **Product Identification:** Supports product names, codes, descriptions, specifications, and alternative names.
- **Clarification Handling:** Presents matching choices when a search is ambiguous instead of automatically selecting an uncertain result.
- **Product Details:** Retrieves verified product information from the catalogue.
- **Shortlist Management:** Adds products, merges quantities for duplicate product IDs, and displays the shortlist.
- **State Persistence:** Uses LangGraph checkpointing to preserve conversation and shortlist state across turns.
- **Input Validation:** Handles invalid product IDs and non-positive quantities.
- **Output Limiting:** Keeps tool responses within the required 2,000-character limit.
- **Middleware Logging:** Logs synchronous and asynchronous model calls.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| LangChain | Agent creation and tool integration |
| LangGraph | Agent state and checkpointing |
| Scikit-learn | TF-IDF vectorisation and similarity |
| NumPy | Numerical operations |

## 4. Project Structure

```text
product-catalog-kit-master/
├── agent/
│   ├── graph.py
│   ├── state.py
│   ├── prompts.py
│   └── middleware.py
├── tools/
│   └── product_tools.py
├── services/
│   ├── hybrid_search.py
│   └── product_aliases.py
├── catalog/
├── data/
├── eval/
├── evaluation/
├── requirements.txt
├── .gitignore
└── README.md
```

## 5. Available Agent Tools

| Tool | Description |
|---|---|
| `search_products` | Searches the catalogue and returns matches or clarification choices. |
| `get_product_details` | Retrieves verified details for a selected product. |
| `add_to_shortlist` | Adds a validated product and quantity to the shortlist. |
| `view_shortlist` | Displays shortlisted products and merged quantities. |

## 6. Search and Selection Logic

The hybrid search implementation combines:

- TF-IDF similarity.
- Keyword matching.
- Product aliases.
- Exact product-code and product-name matching.
- Measurement matching.
- Agreement bonus when search methods identify the same product.

The current scoring weights are:

- Semantic similarity: 0.40
- Keyword matching: 0.40
- Exact code bonus: 0.25
- Exact name bonus: 0.10
- Agreement bonus: 0.05
- Measurement bonus: 0.12

The agent uses confidence and ranking-margin thresholds to determine whether to automatically select a product or request clarification.

## 7. State Management

The agent maintains:

- Conversation messages.
- Selected product.
- Product shortlist.

A custom shortlist reducer supports:

- Appending new products.
- Combining quantities for duplicate product IDs.
- Replacing the existing shortlist.

A LangGraph `MemorySaver` checkpointer maintains state across invocations using the same thread ID and agent instance.

## 8. Installation

### Prerequisites

- Python 3.12
- pip

### Setup

Clone or download the project repository.

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 9. Running and Testing

The evaluation scripts can be executed from the project root:

```bash
python -m evaluation.test_state
python -m evaluation.test_tools_runtime
python -m evaluation.test_agent
python -m evaluation.test_agent_persistence
python -m evaluation.test_agent_clarification
python -m evaluation.test_agent_selection
python -m evaluation.test_invalid_product
python -m evaluation.test_invalid_quantity
python -m evaluation.test_tool_output_limit
```

The agent tests currently use a fake model for deterministic testing. A real model provider and API credentials are needed for live language-model interactions.

## 10. Evaluation Results

The hybrid search was evaluated using the 20 supplied queries in `eval/queries.json`.

| Metric | Result |
|---|---:|
| Initial top-1 accuracy | 50% (10/20) |
| Improved top-1 accuracy | 100% (20/20) |
| Automatic selection coverage after tuning | 65% (13/20) |
| Incorrect automatic selections | 0 |
| Clarification requests after tuning | 35% (7/20) |

The alias dictionary and matching improvements were developed using the supplied evaluation queries. Therefore, further testing with independent queries is required to assess generalisation.

## 11. Known Limitations and Future Improvements

- Product aliases require ongoing maintenance.
- The evaluation dataset contains only 20 queries.
- Independent test queries are needed to assess generalisation.
- The current checkpoint uses in-memory storage and does not persist across application restarts.
- A production deployment could use a persistent database-backed checkpointer and a more advanced semantic retrieval model.

## 12. Author

Developed as part of the Sudu Product Catalog Research Agent technical assessment.