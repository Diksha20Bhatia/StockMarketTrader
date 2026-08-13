# Stock Investment Dashboard - Backend

FastAPI backend with LangGraph orchestration for AI-powered stock recommendations.

## Setup

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys and database credentials
```

4. Run database migrations:
```bash
alembic upgrade head
```

5. Start the server:
```bash
python main.py
```

The API will be available at http://localhost:8000
API documentation at http://localhost:8000/docs

## API Endpoints

See `/docs/API.md` for complete endpoint documentation.

## Project Structure

```
backend/
├── app/
│   ├── api/              # API routes
│   ├── core/             # Core configuration
│   ├── db/               # Database models and session
│   ├── services/         # Business logic
│   ├── agents/           # LangGraph agents
│   ├── mcp_client/       # MCP client integration
│   └── scheduler/        # Background tasks
├── alembic/           # Database migrations
├── tests/             # Unit and integration tests
├── main.py            # Application entry point
└── requirements.txt   # Python dependencies
```