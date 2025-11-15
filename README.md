# Recruito Backend API

FastAPI backend for Recruito chatbot with LangChain, LangGraph, PostgreSQL, VectorDB, and Grok integration.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up PostgreSQL database:
```bash
# Install PostgreSQL and pgvector extension
# Create database
createdb recruito_db

# Enable pgvector extension
psql recruito_db -c "CREATE EXTENSION vector;"
```

3. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Run the server:
```bash
uvicorn main:app --reload
```

## API Endpoints

- `GET /` - API info
- `GET /health` - Health check
- `POST /chat` - Send chat message
- `GET /conversations/{session_id}` - Get conversation history
- `DELETE /conversations/{session_id}` - Delete conversation

## Environment Variables

See `.env.example` for required configuration.

