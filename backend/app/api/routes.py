import io

import pandas as pd
from fastapi import APIRouter, HTTPException, UploadFile, File
from app.services.regresi_service import regresi_service

router = APIRouter()


@router.get("/health")
def health_check():
    return {"status": "ok", "app": "Sewa Jas Regresi API", "model": "Regresi Linear (OLS)"}


@router.get("/stats/summary")
def get_summary():
    """Ringkasan hasil regresi (dipakai halaman Ringkasan)."""
    return regresi_service.get_ringkasan()


@router.get("/regresi/ringkasan")
def get_ringkasan():
    return regresi_service.get_ringkasan()


@router.get("/regresi/evaluasi")
def get_evaluasi_model():
    rows = regresi_service.get_evaluasi_model()
    if not rows:
        raise HTTPException(status_code=404, detail="Data evaluasi model tidak ditemukan.")
    return rows


@router.get("/regresi/prediksi")
def get_prediksi():
    rows = regresi_service.get_prediksi()
    if not rows:
        raise HTTPException(status_code=404, detail="Data prediksi tidak ditemukan.")
    return rows


@router.get("/regresi/prediksi-harian")
def get_prediksi_harian():
    return regresi_service.get_prediksi_harian_ringkas()


@router.get("/regresi/tren")
def get_tren():
    rows = regresi_service.get_tren()
    if not rows:
        raise HTTPException(status_code=404, detail="Data tren per event tidak ditemukan.")
    return rows


@router.get("/regresi/evaluasi-event")
def get_evaluasi_per_event():
    return regresi_service.get_evaluasi_per_event()


@router.get("/regresi/walk-forward")
def get_walk_forward():
    return regresi_service.get_walk_forward()


@router.get("/regresi/harian")
def get_harian():
    rows = regresi_service.get_harian()
    if not rows:
        raise HTTPException(status_code=404, detail="Data harian tidak ditemukan.")
    return rows


@router.get("/regresi/eda")
def get_eda_regresi():
    return regresi_service.get_eda()


@router.get("/regresi/event-harian")
def get_event_harian():
    rows = regresi_service.get_event_harian()
    if not rows:
        raise HTTPException(status_code=404, detail="Data harian per event tidak ditemukan.")
    return rows


@router.get("/regresi/grafik")
def get_grafik():
    return regresi_service.get_grafik()
