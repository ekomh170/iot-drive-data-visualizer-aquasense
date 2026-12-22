"""Membaca konfigurasi dari file .env."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

CREDENTIALS_FILE = BASE_DIR / "credentials" / "credentials.json"
TOKEN_FILE = BASE_DIR / "credentials" / "token.json"
OUTPUT_DIR = BASE_DIR / "output"
LOG_FILE = BASE_DIR / "logs" / "app.log"


@dataclass(frozen=True)
class Config:
    drive_folder_name: str
    download_dir: Path


def load_config() -> Config:
    load_dotenv(BASE_DIR / ".env")
    download_dir = BASE_DIR / (os.getenv("DOWNLOAD_DIR") or "downloads")
    for folder in (download_dir, OUTPUT_DIR, LOG_FILE.parent, TOKEN_FILE.parent):
        folder.mkdir(parents=True, exist_ok=True)
    return Config(
        drive_folder_name=os.getenv("DRIVE_FOLDER_NAME") or "IoT-Webcam-Captures",
        download_dir=download_dir,
    )
