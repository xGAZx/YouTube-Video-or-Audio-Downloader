import os
import re
import threading
import subprocess
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

from yt_dlp import YoutubeDL

APP_TITLE = "YouTube Downloader"

#Set your Own Custom Directory below 
OUTPUT_DIR = Path("downloads")
OUTPUT_DIR.mkdir(exist_ok=True)


def sanitize_filename(name: str) -> str:

    #Make filenames safe for Windows.

    name = re.sub(r'[<>:"/\\|?*]+', "_", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name[:180] if len(name) > 180 else name


def get_video_info(url: str) -> dict:

    #Fetch metadata without downloading the file.
 
    opts = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
    }
    with YoutubeDL(opts) as ydl:
        return ydl.extract_info(url, download=False)


def build_output_template(title: str) -> str:
    safe_title = sanitize_filename(title)
    return str(OUTPUT_DIR / f"{safe_title}.%(ext)s")


def ytdlp_hook(data: dict, status_callback):
   
    #yt-dlp progress hook.
   
    status = data.get("status")

    if status == "downloading":
        total = data.get("total_bytes") or data.get("total_bytes_estimate")
        downloaded = data.get("downloaded_bytes", 0)
        speed = data.get("speed")
        eta = data.get("eta")

        percent = ""
        if total:
            try:
                pct = downloaded / total * 100
                percent = f"{pct:.1f}%"
            except ZeroDivisionError:
                percent = ""

        speed_text = f" | {format_bytes(speed)}/s" if speed else ""
        eta_text = f" | ETA: {eta}s" if eta is not None else ""

        status_callback(f"Downloading... {percent}{speed_text}{eta_text}")

    elif status == "finished":
        status_callback("Download finished. Processing with FFmpeg...")


def format_bytes(num):
    if num is None:
        return "0 B"

    units = ["B", "KB", "MB", "GB", "TB"]
    value = float(num)

    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.1f} {unit}"
        value /= 1024


def download_wav(url: str, status_callback) -> Path:
    info = get_video_info(url)
    title = info.get("title", "audio")
    safe_title = sanitize_filename(title)
    output_template = build_output_template(title)
    final_path = OUTPUT_DIR / f"{safe_title}.wav"

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "noplaylist": True,
        "quiet": False,
        "no_warnings": False,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
            }
        ],
        "progress_hooks": [lambda d: ytdlp_hook(d, status_callback)],
    }

    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    if not final_path.exists():
        raise FileNotFoundError(f"WAV file was not created:\n{final_path}")

    return final_path


def download_mp3(url: str, status_callback) -> Path:
    info = get_video_info(url)
    title = info.get("title", "audio")
    safe_title = sanitize_filename(title)
    output_template = build_output_template(title)
    final_path = OUTPUT_DIR / f"{safe_title}.mp3"

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "noplaylist": True,
        "quiet": False,
        "no_warnings": False,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "320",
            }
        ],
        "progress_hooks": [lambda d: ytdlp_hook(d, status_callback)],
    }

    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    if not final_path.exists():
        raise FileNotFoundError(f"MP3 file was not created:\n{final_path}")

    return final_path


def download_mp4(url: str, status_callback) -> Path:
    info = get_video_info(url)
    title = info.get("title", "video")
    safe_title = sanitize_filename(title)
    output_template = build_output_template(title)
    final_path = OUTPUT_DIR / f"{safe_title}.mp4"

    ydl_opts = {
        "format": (
            "bestvideo[ext=mp4]+bestaudio[ext=m4a]/"
            "best[ext=mp4]/"
            "bestvideo+bestaudio/"
            "best"
        ),
        "merge_output_format": "mp4",
        "outtmpl": output_template,
        "noplaylist": True,
        "quiet": False,
        "no_warnings": False,
        "progress_hooks": [lambda d: ytdlp_hook(d, status_callback)],
    }

    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    if not final_path.exists():
        raise FileNotFoundError(f"MP4 file was not created:\n{final_path}")

    return final_path


class DownloaderApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("760x290")
        self.root.minsize(760, 290)

        self.is_busy = False

        self.url_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Idle")
        self.output_var = tk.StringVar(value="Your output file path will appear here")

        self.build_ui()

    def build_ui(self):
        main = ttk.Frame(self.root, padding=16)
        main.pack(fill="both", expand=True)

        title = ttk.Label(main, text="YouTube Downloader", font=("Segoe UI", 16, "bold"))
        title.pack(anchor="w", pady=(0, 12))

        desc = ttk.Label(main, text="Paste a YouTube link and choose output format.")
        desc.pack(anchor="w", pady=(0, 10))

        ttk.Label(main, text="YouTube URL").pack(anchor="w")

        url_entry = ttk.Entry(main, textvariable=self.url_var, width=95)
        url_entry.pack(fill="x", pady=(4, 12))
        url_entry.focus()

        button_row = ttk.Frame(main)
        button_row.pack(fill="x", pady=(0, 12))

        self.wav_btn = ttk.Button(button_row, text="Download WAV", command=lambda: self.start_job("wav"))
        self.wav_btn.pack(side="left", padx=(0, 8))

        self.mp3_btn = ttk.Button(button_row, text="Download MP3", command=lambda: self.start_job("mp3"))
        self.mp3_btn.pack(side="left", padx=(0, 8))

        self.mp4_btn = ttk.Button(button_row, text="Download MP4", command=lambda: self.start_job("mp4"))
        self.mp4_btn.pack(side="left", padx=(0, 8))

        self.open_btn = ttk.Button(button_row, text="Open Downloads Folder", command=self.open_downloads_folder)
        self.open_btn.pack(side="left")

        ttk.Label(main, text="Status").pack(anchor="w")

        self.status_value = ttk.Label(
            main,
            textvariable=self.status_var,
            relief="sunken",
            padding=8
        )
        self.status_value.pack(fill="x", pady=(4, 12))

        ttk.Label(main, text="Last Output").pack(anchor="w")

        self.output_value = ttk.Label(
            main,
            textvariable=self.output_var,
            relief="sunken",
            padding=8,
            wraplength=700
        )
        self.output_value.pack(fill="x", pady=(4, 0))

    def set_busy(self, busy: bool):
        self.is_busy = busy
        state = "disabled" if busy else "normal"
        self.wav_btn.config(state=state)
        self.mp3_btn.config(state=state)
        self.mp4_btn.config(state=state)

    def update_status(self, message: str):
        self.root.after(0, lambda: self.status_var.set(message))

    def update_output(self, message: str):
        self.root.after(0, lambda: self.output_var.set(message))

    def validate_url(self, url: str) -> bool:
        return url.startswith("http://") or url.startswith("https://")

    def start_job(self, mode: str):
        if self.is_busy:
            messagebox.showwarning("Busy", "A download is already running.")
            return

        url = self.url_var.get().strip()

        if not url:
            messagebox.showerror("Error", "Paste a YouTube URL first.")
            return

        if not self.validate_url(url):
            messagebox.showerror("Error", "That does not look like a valid URL.")
            return

        self.set_busy(True)
        self.update_status(f"Starting {mode.upper()} download...")
        self.update_output("")

        thread = threading.Thread(target=self.run_job, args=(mode, url), daemon=True)
        thread.start()

    def run_job(self, mode: str, url: str):
        try:
            if mode == "wav":
                final_path = download_wav(url, self.update_status)
            elif mode == "mp3":
                final_path = download_mp3(url, self.update_status)
            elif mode == "mp4":
                final_path = download_mp4(url, self.update_status)
            else:
                raise ValueError(f"Unknown mode: {mode}")

            self.update_status("Done")
            self.update_output(str(final_path.resolve()))

            self.root.after(
                0,
                lambda: messagebox.showinfo("Success", f"Saved to:\n{final_path.resolve()}")
            )

        except Exception as e:
            self.update_status("Failed")
            self.update_output("")
            self.root.after(
                0,
                lambda: messagebox.showerror("Download Failed", str(e))
            )

        finally:
            self.root.after(0, lambda: self.set_busy(False))

    def open_downloads_folder(self):
        OUTPUT_DIR.mkdir(exist_ok=True)
        path = str(OUTPUT_DIR.resolve())

        try:
            if os.name == "nt":
                os.startfile(path)
            elif os.name == "posix":
                subprocess.Popen(["xdg-open", path])
            else:
                messagebox.showinfo("Folder", path)
        except Exception:
            messagebox.showinfo("Folder", path)


def main():
    root = tk.Tk()
    app = DownloaderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()