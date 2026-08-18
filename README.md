# intelMeshAI

An AI-powered application with an Angular frontend and Python (FastAPI) backend.

## Project Structure

```
intelMeshAI/
├── frontend/          # Angular 21 app
├── backend/           # Python FastAPI server
├── docs/              # Project documentation
├── _bmad/             # BMad Method configuration
├── _bmad-output/      # BMad generated artifacts
└── .github/skills/    # BMad skills for GitHub Copilot
```

## Getting Started

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate      # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
ng serve
```

The frontend runs on `http://localhost:4200` and the backend API on `http://localhost:8000`.

## BMad Method

This project uses the BMad Method for AI-driven agile development. Invoke `bmad-help` in GitHub Copilot chat for guidance.
