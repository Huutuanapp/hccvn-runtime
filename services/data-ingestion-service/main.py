# ============================================
# File: hccvn-runtime/services/data-ingestion-service/main.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): os, uvicorn, app.main
# Imports (VI): os, uvicorn, app.main
# Functions (EN): main
# Functions (VI): main
# Classes (EN): none
# Classes (VI): none
# Variables (EN): none
# Variables (VI): none
# ============================================
import os
import uvicorn

from app.main import app


def main() -> None:
    """EN: Run the data ingestion FastAPI application. VI: Chay ung dung FastAPI ingestion."""
    port = int(os.getenv("PORT", "8082"))
    env = os.getenv("ENV", "").lower()
    reload = env != "production"
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=reload)


if __name__ == "__main__":
    main()