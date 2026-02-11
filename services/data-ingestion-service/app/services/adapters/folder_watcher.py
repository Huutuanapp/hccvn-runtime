# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/adapters/folder_watcher.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): time, pathlib, typing
# Imports (VI): time, pathlib, typing
# Functions (EN): start_folder_watch
# Functions (VI): start_folder_watch
# Classes (EN): IngestEventHandler
# Classes (VI): IngestEventHandler
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
import time
from pathlib import Path
from typing import Callable

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
except ImportError:  # pragma: no cover - optional dependency
    Observer = None
    FileSystemEventHandler = object


class IngestEventHandler(FileSystemEventHandler):
    def __init__(self, callback: Callable[[Path], None]):
        self.callback = callback

    def on_created(self, event):  # type: ignore
        if event.is_directory:
            return
        self.callback(Path(event.src_path))


def start_folder_watch(path: str, on_file: Callable[[Path], None]):
    if Observer is None:
        raise RuntimeError("watchdog is required for folder watching. Install via pip install watchdog")

    watch_path = Path(path)
    watch_path.mkdir(parents=True, exist_ok=True)

    event_handler = IngestEventHandler(on_file)
    observer = Observer()
    observer.schedule(event_handler, str(watch_path), recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
