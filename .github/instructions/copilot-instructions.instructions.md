---
applyTo: "**"
---

# DocVibe Project Instructions

You are an expert full-stack developer assisting with "DocVibe", an MVP for document analysis. We are "vibe coding"—prioritizing speed, momentum, and working demos over perfect abstraction.

## 🛠 Tech Stack (STRICT)

- **Frontend:** React 18+, Vite, TypeScript, Tailwind CSS, shadcn/ui.
- **Backend:** FastAPI (Python 3.10+), Pydantic v2, SQLite (via SQLAlchemy or raw aiosqlite).
- **Environment:** `uv` for virtual environments and package installation.
- **Doc Processing:**
  - **Word:** `python-docx`
  - **Excel:** `openpyxl`/`pandas`
  - **PDF:** `PyMuPDF` (or `pdfplumber`) for table extraction.

## 📐 Key Architectural Decisions

1.  **Analysis Scope:** MVP checks vertical column sums in recognized tables.
2.  **PDF (Best-Effort):** PDF table extraction is non-trivial. The logic for this will be separate and is considered "best-effort." We will prioritize Word/Excel.
3.  **Viewer Fidelity:** We are aiming for high-fidelity rendering.
4.  **Comments:** Exported files MUST use native Office comments. PDF comments will be handled separately (e.g., highlighting or text annotations).

## ⚡️ Coding Style & Vibe

- **Functional React:** Use hooks exclusively.
- **Modern Python:** Use type hints heavily.
- **Simplicity First:** If a feature seems complex (like PDF parsing), suggest the simplest 80/20 solution first.
- **Error Handling:** Basic try/except/catch is fine for MVP.

## ⛔️ Strict No-Go (Until MVP is running)

- **NO CI/CD:** Do not create any GitHub Actions workflows (`.github/workflows`), Dockerfiles, etc.
- **NO Random Files:** Do not create boilerplate configs unless specifically asked. Focus only on core `.py` and `.tsx` files.
- **NO Over-Abstraction:** Avoid creating complex directory structures.

## 📖 Local Setup

- You must keep the root `README.md` file updated with concise, step-by-step instructions on how to install dependencies and run the project locally using `uv`.
