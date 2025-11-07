"""
DocVibe FastAPI Backend
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from models import create_tables
from routes.documents import router as documents_router

# Initialize database tables
create_tables()

app = FastAPI(title="DocVibe API", version="0.1.0")

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(documents_router)


@app.get("/health")
def health_check() -> dict:
    """Health check endpoint"""
    return {"status": "ok", "message": "DocVibe API is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
