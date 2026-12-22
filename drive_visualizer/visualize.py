"""Membuat tampilan visual dari data Google Drive: galeri gambar dan dua grafik."""

from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator
from PIL import Image

from drive_visualizer.drive_client import DriveImage

GALLERY_SIZE = 8
GALLERY_COLUMNS = 4
MONTHS = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]

# Tanggal bantu: semua titik di grafik waktu digambar di tanggal ini,
# jadi sumbu x hanya menunjukkan jam.
ANCHOR_DATE = date(2000, 1, 1)

# Warna
SURFACE = "#ffffff"
INK = "#191919"  # teks utama
INK_MUTED = "#666666"  # teks sumbu dan keterangan
GRID = "#e7e7e7"
BASELINE = "#c2c2c2"
SERIES = "#257de0"  # titik dan garis data

STYLE = {
    "font.family": ["Segoe UI", "DejaVu Sans"],
    "font.size": 10,
    "text.color": INK,
    "axes.labelcolor": INK_MUTED,
    "xtick.color": INK_MUTED,
    "ytick.color": INK_MUTED,
}


def build_dashboard(
    items: list[tuple[DriveImage, Path]], folder_name: str, fetched_at: datetime
) -> Figure:
    """Menyusun satu tampilan berisi galeri dan grafik.

    items berisi pasangan (data gambar di Drive, file hasil unduhan),
    urut dari gambar terlama ke terbaru.
    """
    plt.rcParams.update(STYLE)
    images = [image for image, _ in items]
    # dpi 72 supaya jendelanya muat di layar laptop 1080p. File PNG tetap disimpan
    # dengan dpi yang diatur di main.py, jadi resolusinya tidak berubah.
    fig = plt.figure(figsize=(14, 10.5), dpi=72, facecolor=SURFACE)
    left = 0.08  # ruang untuk label tanggal di kiri grafik

    total_mb = f"{sum(image.size for image in images) / 1024**2:.1f}".replace(".", ",")
    days = len({image.taken.date() for image in images})
    fig.text(left, 0.955, f"Data Google Drive: {folder_name}", fontsize=18, fontweight="semibold")
    fig.text(
        left,
        0.925,
        f"{len(images)} gambar, {total_mb} MB, {days} hari. "
        f"Diambil lewat Google Drive API pada {_time_label(fetched_at)}.",
        fontsize=11,
        color=INK_MUTED,
    )

    outer = fig.add_gridspec(
        2, 1, height_ratios=[1.8, 1], left=left, right=0.97, top=0.85, bottom=0.08, hspace=0.25
    )
    fig.text(left, 0.875, "Gambar terbaru", fontsize=12, fontweight="semibold")
    _plot_gallery(fig, outer[0].subgridspec(2, GALLERY_COLUMNS, hspace=0.2, wspace=0.06), items)

    charts = outer[1].subgridspec(1, 2, wspace=0.22)
    _plot_capture_times(fig.add_subplot(charts[0]), images)
    _plot_file_sizes(fig.add_subplot(charts[1]), images)
    return fig


def _plot_gallery(fig: Figure, spec, items: list[tuple[DriveImage, Path]]) -> None:
    """Menampilkan beberapa gambar terbaru, dari kiri atas ke kanan bawah."""
    latest = items[-GALLERY_SIZE:]
    for index in range(GALLERY_SIZE):
        ax = fig.add_subplot(spec[index // GALLERY_COLUMNS, index % GALLERY_COLUMNS])
        ax.axis("off")
        if index >= len(latest):
            continue
        image, path = latest[index]
        ax.set_title(_time_label(image.taken), fontsize=10, color=INK_MUTED, loc="left", pad=4)
        try:
            with Image.open(path) as picture:
                thumbnail = picture.convert("RGB")
            thumbnail.thumbnail((640, 360))
            ax.imshow(thumbnail)
        except OSError:
            ax.text(0.5, 0.5, "Gambar gagal dibuka", ha="center", va="center",
                    transform=ax.transAxes, color=INK_MUTED)


def _plot_capture_times(ax: Axes, images: list[DriveImage]) -> None:
    """Satu baris per hari, satu titik per gambar. Jarak antartitik = jarak antargambar."""
    days = sorted({image.taken.date() for image in images})
    row = {day: index for index, day in enumerate(days)}
    counts = Counter(image.taken.date() for image in images)

    xs = [datetime.combine(ANCHOR_DATE, image.taken.time()) for image in images]
    ys = [row[image.taken.date()] for image in images]
    ax.scatter(xs, ys, s=64, color=SERIES, edgecolors=SURFACE, linewidths=2, zorder=3)

    # Sumbu x dimulai dan diakhiri di jam bulat di sekitar data.
    start = min(xs).replace(minute=0, second=0, microsecond=0)
    end = max(xs).replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    ax.set_xlim(start, end)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax.set_xlabel("Jam pengambilan")

    ax.set_yticks(list(row.values()), [f"{_day_label(day)}\n{counts[day]} gambar" for day in days])
    ax.set_ylim(len(days) - 0.5, -0.5)  # hari pertama di atas

    _style(ax, grid_axis="both")
    ax.set_title("Waktu pengambilan per hari", loc="left", fontsize=12, fontweight="semibold", pad=12)


def _plot_file_sizes(ax: Axes, images: list[DriveImage]) -> None:
    """Ukuran file tiap gambar. Gambar gelap atau rusak biasanya jauh lebih kecil."""
    order = list(range(1, len(images) + 1))
    sizes = [image.size / 1024 for image in images]
    ax.plot(order, sizes, color=SERIES, linewidth=2, solid_joinstyle="round",
            solid_capstyle="round", zorder=2)
    if len(images) <= 60:
        ax.scatter(order, sizes, s=64, color=SERIES, edgecolors=SURFACE, linewidths=2, zorder=3)

    # Hanya nilai terbesar dan terkecil yang diberi label, sisanya dibaca dari sumbu.
    largest = max(range(len(sizes)), key=sizes.__getitem__)
    smallest = min(range(len(sizes)), key=sizes.__getitem__)
    labels = {largest: ("terbesar", 10)}
    if smallest != largest:
        below_room = sizes[smallest] / sizes[largest] > 0.3
        labels[smallest] = ("terkecil", -18 if below_room else 10)
    for index, (word, offset) in labels.items():
        position = order[index] / len(order)
        align = "left" if position < 0.3 else "right" if position > 0.7 else "center"
        ax.annotate(
            f"{word}: {sizes[index]:.0f} KB",
            xy=(order[index], sizes[index]),
            xytext=(0, offset),
            textcoords="offset points",
            ha=align,
            fontsize=9,
            color=INK,
        )

    ax.set_xlim(0.5, len(images) + 0.5)
    ax.set_ylim(0, max(max(sizes), 1) * 1.25)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_xlabel("Urutan gambar, dari yang terlama")

    _style(ax, grid_axis="y")
    ax.set_title("Ukuran file per gambar (KB)", loc="left", fontsize=12, fontweight="semibold", pad=12)


def _style(ax: Axes, grid_axis: str) -> None:
    """Garis bantu tipis dan abu-abu supaya data yang paling menonjol."""
    ax.set_facecolor(SURFACE)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(BASELINE)
    ax.grid(axis=grid_axis, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=6)


def _day_label(day: date) -> str:
    return f"{day.day} {MONTHS[day.month - 1]} {day.year}"


def _time_label(moment: datetime) -> str:
    return f"{_day_label(moment.date())}, {moment:%H:%M:%S}"
