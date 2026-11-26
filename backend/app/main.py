from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import CORS_ORIGINS
from app.api.routes import router as api_router

app = FastAPI(
    title="Sewa Jas Regresi API",
    description="FastAPI Backend untuk Analisis Tren dan Prediksi Jumlah Penyewaan Jas (Regresi Linear)",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


@app.get("/")
def root():
    return {
        "message": "Sewa Jas Tanjungpinang - Regresi Linear API is running",
        "model": "M1 Hari ke (OLS)",
        "documentation": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
