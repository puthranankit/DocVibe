# 🚀 DocVibe - Document Analyser MVP

This project is a document analyser that checks calculations in `.docx`, `.xlsx`, and `.pdf` files.

## STATUS

**MVP: In Progress** 🚧

---

## 💻 How to Run Locally

### Prerequisites

Install `uv` for Python environment management:

```bash
# On macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows (PowerShell)
irm https://astral.sh/uv/install.ps1 | iex
```

### Backend Setup (FastAPI + Python)

```bash
cd backend

# Create and activate a virtual environment
uv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
uv pip install -r requirements.txt

# Run the server (auto-reload enabled)
uvicorn main:app --reload
```

The backend will be available at `http://localhost:8000`

### Frontend Setup (React + Vite)

In a new terminal:

```bash
cd frontend

# Install dependencies
npm install

# Run the dev server
npm run dev
```

The frontend will be available at `http://localhost:5173`

### Tech Stack

- **Backend:** FastAPI, Uvicorn, SQLAlchemy, python-docx, openpyxl, pandas, pymupdf
- **Frontend:** React 18, Vite, TypeScript, Tailwind CSS, shadcn/ui, axios, react-dropzone
