# AI Merge Conflict Resolution Platform

An enterprise-grade platform for analyzing and resolving Git merge conflicts using AI. Built with React, TypeScript, FastAPI, and PostgreSQL.

![AI Merge Platform](https://img.shields.io/badge/AI-Merge%20Platform-blue)
![Python](https://img.shields.io/badge/Python-3.11+-green)
![React](https://img.shields.io/badge/React-18-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green)

## Features

- **Upload Git Repository**: Clone any Git repository (GitHub, GitLab, etc.)
- **Detect Merge Conflicts**: Automatically identify conflicting files between branches
- **Side-by-Side View**: Compare both versions with syntax highlighting
- **AI Analysis**: Get detailed explanations of why conflicts occurred
- **Smart Merge**: AI-generated merge suggestions with confidence scores
- **Interactive Editor**: Edit and refine merge results with Monaco editor
- **Commit & Push**: Save merges directly to your repository

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend                              │
│                    (React + TypeScript)                     │
│                                                             │
│  ┌─────────┐  ┌─────────────┐  ┌────────────────────────┐   │
│  │Upload   │  │Conflict     │  │Merge Editor            │   │
│  │Repo     │  │Viewer       │  │(Monaco)                │   │
│  └────┬────┘  └──────┬──────┘  └───────────┬────────────┘   │
└───────┼─────────────┼─────────────────────┼────────────────┘
        │             │                     │
        ▼             ▼                     ▼
┌─────────────────────────────────────────────────────────────┐
│                        Backend                               │
│                      (FastAPI)                               │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │Git Service   │  │AI Analysis   │  │Repository Service│   │
│  │              │  │(OpenAI GPT-4)│  │                  │   │
│  └──────┬───────┘  └──────┬───────┘  └────────┬─────────┘   │
└─────────┼─────────────────┼───────────────────┼─────────────┘
          │                 │                   │
          ▼                 ▼                   ▼
   ┌──────────────┐  ┌──────────────┐   ┌──────────────┐
   │   Git CLI    │  │  OpenAI API  │   │  PostgreSQL  │
   └──────────────┘  └──────────────┘   └──────────────┘
```

## Tech Stack

### Frontend
- React 18 with TypeScript
- Vite for build tooling
- Monaco Editor for code editing
- Tailwind CSS for styling
- React Hot Toast for notifications
- Axios for API calls

### Backend
- FastAPI with async support
- SQLAlchemy with asyncpg
- PostgreSQL for data persistence
- OpenAI GPT-4 for AI analysis
- GitPython/Python Git for Git operations

## Getting Started

### Prerequisites

- Docker & Docker Compose
- OpenAI API Key

### Quick Start with Docker

1. Clone the repository:
```bash
git clone <your-repo-url>
cd merge-platform
```

2. Create environment file:
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

3. Start the services:
```bash
docker-compose up -d
```

4. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Manual Development Setup

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your settings

# Run the server
uvicorn app.main:app --reload
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

## Project Structure

```
merge-platform/
├── backend/
│   ├── app/
│   │   ├── api/              # API routes
│   │   ├── application/      # Use cases & interfaces
│   │   ├── core/             # Config & exceptions
│   │   ├── domain/           # Domain entities
│   │   ├── infrastructure/   # Service implementations
│   │   └── presentation/     # Schemas & middleware
│   ├── tests/                # Unit tests
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── context/           # React context
│   │   ├── services/          # API services
│   │   ├── types/             # TypeScript types
│   │   └── test/              # Tests
│   ├── package.json
│   ├── vite.config.ts
│   └── Dockerfile
│
├── docker-compose.yml
└── README.md
```

## API Endpoints

### Repositories
- `POST /api/v1/repositories` - Upload/clone a repository
- `GET /api/v1/repositories/{id}` - Get repository details
- `DELETE /api/v1/repositories/{id}` - Delete repository
- `GET /api/v1/repositories/{id}/branches` - List branches
- `POST /api/v1/repositories/{id}/checkout` - Checkout branch

### Conflicts
- `POST /api/v1/repositories/{id}/conflicts/detect` - Detect conflicts
- `POST /api/v1/repositories/{id}/conflicts/analyze/{file_path}` - Analyze conflict
- `POST /api/v1/repositories/{id}/conflicts/resolve/{file_path}` - Generate merge
- `POST /api/v1/repositories/{id}/conflicts/apply/{file_path}` - Apply resolution

### Merges
- `POST /api/v1/repositories/{id}/merges/commit` - Commit merge
- `POST /api/v1/repositories/{id}/merges/abort` - Abort merge

## Usage Flow

1. **Upload Repository**: Enter a Git URL (GitHub, GitLab, etc.)
2. **Select Branches**: Choose source and target branches
3. **View Conflicts**: See all conflicting files in a list
4. **Analyze**: Click "Analyze with AI" for detailed conflict explanation
5. **Generate Merge**: Click "Generate Merge" to get AI-suggested resolution
6. **Edit**: Modify the generated merge in the Monaco editor
7. **Commit**: Enter author info and commit the merge

## Testing

### Backend Tests
```bash
cd backend
pytest -v
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | postgresql+asyncpg://postgres:postgres@localhost:5432/merge_platform |
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `OPENAI_MODEL` | OpenAI model to use | gpt-4o |
| `REPOS_BASE_PATH` | Path for cloned repos | /tmp/merge_platform/repos |
| `CORS_ORIGINS` | Allowed CORS origins | http://localhost:3000 |

## License

MIT License - see LICENSE file for details

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

---

Built with ❤️ by OpenHands
