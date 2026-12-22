"""Mengambil gambar dari Google Drive, lalu menampilkannya dalam bentuk visual."""

import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path

import httplib2
import matplotlib
import matplotlib.pyplot as plt
from google.auth.exceptions import GoogleAuthError
from googleapiclient.errors import HttpError

from drive_visualizer import config as cfg
from drive_visualizer.drive_client import DriveClient, DriveImage, login
from drive_visualizer.logger import setup_logger
from drive_visualizer.visualize import build_dashboard

# Kesalahan saat menghubungi Google Drive atau menyimpan file.
API_ERRORS = (HttpError, GoogleAuthError, httplib2.HttpLib2Error, OSError)


def fetch_images(drive: DriveClient, config, log) -> list[tuple[DriveImage, Path]]:
    """Membaca daftar gambar di Drive, lalu mengunduh yang belum ada di laptop."""
    folder_ids = drive.find_folders(config.drive_folder_name)
    if not folder_ids:
        raise SystemExit(
            f"Folder '{config.drive_folder_name}' tidak ditemukan di Google Drive.\n"
            "Pastikan program webcam Tugas 14 sudah pernah mengunggah gambar."
        )
    images = sorted(
        (image for folder_id in folder_ids for image in drive.list_images(folder_id)),
        key=lambda image: image.taken,
    )
    log.info(
        "Ditemukan %d gambar di %d folder %s",
        len(images), len(folder_ids), config.drive_folder_name,
    )

    items, new = [], 0
    for image in images:
        path = config.download_dir / image.folder / image.name
        if drive.download(image, path):
            new += 1
            log.info("Diunduh: %s (%.0f KB)", image.name, image.size / 1024)
        items.append((image, path))
    log.info("%d gambar baru diunduh, %d sudah ada sebelumnya.", new, len(images) - new)
    return items


def save_csv(items: list[tuple[DriveImage, Path]], path: Path) -> None:
    """Menyimpan daftar gambar supaya datanya bisa dibuka di Excel."""
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["nama_file", "folder", "waktu_ambil", "waktu_unggah", "ukuran_kb", "link"])
        for image, _ in items:
            writer.writerow([
                image.name,
                image.folder,
                image.taken.strftime("%Y-%m-%d %H:%M:%S"),
                image.uploaded.strftime("%Y-%m-%d %H:%M:%S"),
                round(image.size / 1024, 1),
                image.link,
            ])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--no-show", action="store_true", help="simpan gambar grafik tanpa membuka jendela"
    )
    args = parser.parse_args()
    if args.no_show:
        matplotlib.use("Agg")

    config = cfg.load_config()
    log = setup_logger(cfg.LOG_FILE)
    drive = DriveClient(login(cfg.CREDENTIALS_FILE, cfg.TOKEN_FILE))

    try:
        items = fetch_images(drive, config, log)
    except API_ERRORS as error:
        log.error("Gagal mengambil data dari Google Drive: %s", error)
        return 1
    if not items:
        log.warning("Folder %s masih kosong, tidak ada yang bisa ditampilkan.", config.drive_folder_name)
        return 1

    csv_file = cfg.OUTPUT_DIR / "daftar_gambar.csv"
    save_csv(items, csv_file)
    log.info("Daftar gambar disimpan: %s", csv_file.relative_to(cfg.BASE_DIR))

    fig = build_dashboard(items, config.drive_folder_name, datetime.now())
    png_file = cfg.OUTPUT_DIR / "dashboard.png"
    fig.savefig(png_file, dpi=120, facecolor=fig.get_facecolor())
    log.info("Tampilan visual disimpan: %s", png_file.relative_to(cfg.BASE_DIR))

    if not args.no_show:
        plt.show()
    return 0


if __name__ == "__main__":
    sys.exit(main())
