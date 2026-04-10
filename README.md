# Legal Contract Risk Analysis System

An AI-driven system for analyzing legal contracts and identifying high-risk clauses using Retrieval-Augmented Generation (RAG) and automated risk assessment.

## Features

- **Document Ingestion**: Support for PDF and text contract files
- **Clause Extraction**: AI-powered extraction of legal clauses using Groq LLM
- **Policy Comparison**: RAG-based comparison against company policy knowledge base
- **Risk Assessment**: Automated risk classification (LOW, MEDIUM, HIGH, CRITICAL)
- **Structured Output**: JSON-based analysis results with detailed recommendations
- **LangGraph Orchestration**: Workflow management using LangGraph
- **FastAPI Backend**: REST API for contract analysis

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Document      │    │   Clause        │    │   Risk          │
│   Loader        │───▶│   Extractor     │───▶│   Analyzer      │
│                 │    │   (Groq LLM)    │    │   (RAG + LLM)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   LangGraph     │    │   Vector Store  │    │   FastAPI       │
│   Workflow      │    │   (FAISS)       │    │   Backend       │
│   Orchestration │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Setup

### Prerequisites

- Python 3.8+
- Groq API key
- Required packages (see requirements.txt)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd risk_analysis
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/Scripts/activate  # Windows
# or
source venv/bin/activate     # Linux/Mac
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your GROQ_API_KEY
```

### Configuration

Create a `.env` file with:
```
GROQ_API_KEY=your_groq_api_key_here
```

## Usage

### Running the API Server

```bash
cd backend
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

### API Endpoints

- `GET /` - API information
- `GET /health` - Health check
- `POST /analyze` - Analyze contract by file path
- `POST /analyze/upload` - Upload and analyze contract file

### Example API Usage

```python
import requests

# Analyze contract by file path
response = requests.post("http://localhost:8000/analyze", json={
    "file_path": "data/contracts/sample_contract.txt",
    "contract_id": "CONTRACT-001"
})

# Upload and analyze
with open("contract.pdf", "rb") as f:
    files = {"file": f}
    response = requests.post("http://localhost:8000/analyze/upload", files=files)
```

### Testing

Run the test script:
```bash
python test_contract_analysis.py
```

## Project Structure

```
risk_analysis/
├── backend/
│   ├── app.py                 # FastAPI application
│   ├── graph/
│   │   └── workflow.py        # LangGraph workflow orchestration
│   ├── models/
│   │   └── __init__.py        # Pydantic models
│   ├── routes/
│   │   └── contract_routes.py # Additional API routes
│   └── services/
│       ├── document_loader.py # Document ingestion
│       ├── clause_extractor.py# Clause extraction with LLM
│       ├── rag_pipeline.py    # RAG for policy comparison
│       └── risk_analyzer.py   # Risk assessment logic
├── data/
│   ├── policies.txt          # Company policy knowledge base
│   └── contracts/
│       └── sample_contract.txt# Sample contract for testing
├── vector_store/             # FAISS vector store for policies
├── test_contract_analysis.py # Test script
├── requirements.txt          # Python dependencies
└── README.md                # This file
```

## Key Components

### Document Loader
- Supports PDF and text files
- Extracts clean text for processing

### Clause Extractor
- Uses Groq LLM (llama3-8b-8192) for clause identification
- Returns structured clause data

### RAG Pipeline
- Creates vector store from company policies
- Performs semantic search for relevant policies
- Compares clauses against policy requirements

### Risk Analyzer
- Assesses individual clause risks
- Calculates overall contract risk level
- Generates actionable recommendations

### LangGraph Workflow
- Orchestrates the entire analysis pipeline
- Handles errors and state management
- Provides structured execution flow

## Risk Assessment

The system classifies risks into four levels:

- **LOW**: Minimal risk, standard clauses
- **MEDIUM**: Moderate concerns, review recommended
- **HIGH**: Significant issues requiring attention
- **CRITICAL**: Severe risks requiring immediate action

## Policy Knowledge Base

The system uses a policy knowledge base stored in `data/policies.txt`. The RAG pipeline:

1. Splits policies into sections
2. Creates embeddings using HuggingFace
3. Stores in FAISS vector database
4. Performs semantic search for relevant policies

## Future Enhancements

- Database integration for analysis history
- User authentication and authorization
- Batch processing capabilities
- Advanced risk scoring algorithms
- Integration with legal research databases
- Multi-language support
- Real-time contract monitoring

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

[Add your license information here]
