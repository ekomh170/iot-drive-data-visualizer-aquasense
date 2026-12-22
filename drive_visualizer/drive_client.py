"""Login ke Google Drive, membaca isi folder, dan mengunduh gambar."""

import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from google.auth.exceptions import RefreshError, TransportError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# Scope yang sama dengan program webcam Tugas 14. Program hanya bisa membaca file
# yang dibuat oleh aplikasi ini, termasuk gambar yang diunggah program webcam.
SCOPES = ["https://www.googleapis.com/auth/drive.file"]
FOLDER_MIME = "application/vnd.google-apps.folder"
FILE_FIELDS = "id, name, mimeType, size, createdTime, webViewLink"
RETRIES = 3

log = logging.getLogger("drive_visualizer")


@dataclass(frozen=True)
class DriveImage:
    id: str
    name: str
    folder: str  # nama subfolder di Drive, misalnya 2026-12-15
    size: int  # byte
    uploaded: datetime  # waktu unggah, waktu lokal
    link: str

    @property
    def taken(self) -> datetime:
        """Waktu pengambilan dari nama file webcam_YYYY-MM-DD_HH-MM-SS.jpg.

        Kalau nama file tidak sesuai pola, waktu unggah yang dipakai.
        """
        try:
            return datetime.strptime(Path(self.name).stem, "webcam_%Y-%m-%d_%H-%M-%S")
        except ValueError:
            return self.uploaded


def login(credentials_file: Path, token_file: Path) -> Credentials:
    """Memakai token yang tersimpan, atau membuka browser untuk login."""
    if token_file.exists():
        creds = Credentials.from_authorized_user_file(str(token_file), SCOPES)
        if creds.valid:
            return creds
        try:
            creds.refresh(Request())
            token_file.write_text(creds.to_json(), encoding="utf-8")
            return creds
        except TransportError:
            raise SystemExit("Tidak bisa terhubung ke Google. Periksa koneksi internet.")
        except RefreshError:
            log.warning("Token sudah tidak berlaku. Silakan login ulang di browser.")

    if not credentials_file.exists():
        raise SystemExit(
            f"File {credentials_file} tidak ditemukan.\n"
            "Ikuti bagian 'Pengaturan Google Drive API' di README.md."
        )
    flow = InstalledAppFlow.from_client_secrets_file(str(credentials_file), SCOPES)
    creds = flow.run_local_server(port=0)
    token_file.write_text(creds.to_json(), encoding="utf-8")
    return creds


class DriveClient:
    def __init__(self, creds: Credentials):
        self._service = build("drive", "v3", credentials=creds, cache_discovery=False)

    def find_folders(self, name: str) -> list[str]:
        """Mencari semua folder dengan nama ini, lalu mengembalikan ID-nya.

        Pencarian tidak dibatasi di halaman utama My Drive, jadi folder yang sudah
        dipindahkan tetap ditemukan. Kalau program webcam membuat folder baru karena
        folder lama dipindahkan, kedua folder ikut dibaca.
        """
        safe_name = name.replace("\\", "\\\\").replace("'", "\\'")
        query = f"name = '{safe_name}' and mimeType = '{FOLDER_MIME}' and trashed = false"
        return [folder["id"] for folder in self._list(query, "id")]

    def list_images(self, folder_id: str, folder_name: str = "") -> list[DriveImage]:
        """Mengambil daftar semua gambar di folder, termasuk yang ada di subfolder."""
        images = []
        for item in self._list(f"'{folder_id}' in parents and trashed = false", FILE_FIELDS):
            if item["mimeType"] == FOLDER_MIME:
                images += self.list_images(item["id"], item["name"])
            elif item["mimeType"].startswith("image/"):
                images.append(
                    DriveImage(
                        id=item["id"],
                        name=item["name"],
                        folder=folder_name,
                        size=int(item.get("size", 0)),
                        uploaded=_to_local_time(item["createdTime"]),
                        link=item["webViewLink"],
                    )
                )
        return images

    def download(self, image: DriveImage, path: Path) -> bool:
        """Mengunduh gambar ke path. Mengembalikan False kalau file sudah ada."""
        if path.exists() and path.stat().st_size == image.size:
            return False
        path.parent.mkdir(parents=True, exist_ok=True)
        # Ditulis ke file .part dulu supaya unduhan yang terputus tidak dianggap selesai.
        part = path.with_name(path.name + ".part")
        request = self._service.files().get_media(fileId=image.id)
        with part.open("wb") as file:
            downloader = MediaIoBaseDownload(file, request)
            done = False
            while not done:
                _, done = downloader.next_chunk(num_retries=RETRIES)
        part.replace(path)
        return True

    def _list(self, query: str, fields: str) -> list[dict]:
        """Menjalankan files.list dan mengambil semua halaman hasilnya."""
        files, page_token = [], None
        while True:
            result = (
                self._service.files()
                .list(
                    q=query,
                    fields=f"nextPageToken, files({fields})",
                    pageSize=1000,
                    pageToken=page_token,
                    orderBy="name",
                )
                .execute(num_retries=RETRIES)
            )
            files += result.get("files", [])
            page_token = result.get("nextPageToken")
            if not page_token:
                return files


def _to_local_time(timestamp: str) -> datetime:
    """Mengubah waktu dari Drive (UTC, misalnya 2026-12-15T14:37:47.123Z) ke waktu lokal."""
    utc = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    return utc.astimezone().replace(tzinfo=None)
