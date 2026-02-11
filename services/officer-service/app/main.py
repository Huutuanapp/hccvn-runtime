# ============================================
# File: hccvn-runtime/services/officer-service/app/main.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi
# Imports (VI): fastapi
# Functions (EN): health
# Functions (VI): health
# Classes (EN): none
# Classes (VI): none
# Variables (EN): app
# Variables (VI): app
# ============================================
from fastapi import FastAPI

app = FastAPI(title="officer-service")


@app.get("/health")
def health():
    return {"status": "ok"}