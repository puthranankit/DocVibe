# VS Code Setup

This directory contains VS Code configuration files for running DocVibe's full stack locally.

## Launch Configurations

### Debug Mode

Open the **Run and Debug** panel (`Cmd+Shift+D` on macOS, `Ctrl+Shift+D` on Windows/Linux) and select:

- **Backend (FastAPI)**: Runs the Python backend with debugger
- **Frontend (Vite)**: Runs the React dev server
- **Full Stack (Backend + Frontend)**: Runs both simultaneously

## Tasks

Open the **Command Palette** (`Cmd+Shift+P`) and type "Tasks: Run Task" to access:

- **Backend: Install Dependencies**: Sets up Python environment with `uv pip install`
- **Backend: Run Server**: Starts FastAPI at `http://localhost:8000`
- **Frontend: Install Dependencies**: Installs Node packages
- **Frontend: Run Dev Server**: Starts Vite at `http://localhost:5173`
- **Full Stack: Run Both**: Starts both servers together (default task)

## Quick Start

1. **Install dependencies** (first time only):

   ```bash
   cd backend && uv pip install -r requirements.txt
   cd ../frontend && npm install
   ```

2. **Run everything**:

   - Press `Cmd+Shift+D` → Select "Full Stack (Backend + Frontend)" → Click play
   - **OR** Press `Cmd+Shift+P` → "Tasks: Run Task" → Select "Full Stack: Run Both"

3. **Open the app**:
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - Health check: http://localhost:8000/health

## Notes

- The backend runs with `--reload` for hot reloading during development
- The frontend dev server includes HMR (Hot Module Replacement)
- Both servers output to the integrated terminal (shared panel)
- Press `Ctrl+C` in the terminal to stop individual servers or use "Stop Debugging" to stop all
