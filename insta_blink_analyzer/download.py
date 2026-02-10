from typing import Optional
import os

def download_instagram(url: str, out_path: Optional[str] = None) -> str:
    try:
        import yt_dlp
    except Exception as e:
        raise RuntimeError("yt-dlp is required. Install with: pip install yt-dlp") from e

    if out_path is None:
        out_path = "%(title)s.%(ext)s"

    ydl_opts = {"outtmpl": out_path, "quiet": True, "no_warnings": True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        return os.path.abspath(filename)
