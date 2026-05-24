from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yt_dlp
from tqdm import tqdm
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import NoTranscriptFound

from .config import DataAcquisitionConfig


class DataAcquisition:
    def __init__(self, config: DataAcquisitionConfig) -> None:
        self.config = config
        self._info: dict[str, Any] | None = None
        self._output_dir: Path | None = None

    @property
    def info(self) -> dict[str, Any]:
        if self._info is None:
            self._info = self.fetch_video_info()
        return self._info

    @property
    def output_dir(self) -> Path:
        if self._output_dir is None:
            self._output_dir = self.prepare_output_dir()
        return self._output_dir

    def fetch_video_info(self) -> dict[str, Any]:
        with yt_dlp.YoutubeDL(self.config.info_ydl_opts) as ydl:
            return ydl.extract_info(self.config.url, download=False)

    def prepare_output_dir(self) -> Path:
        title = self.info.get("title") or self.info.get("id") or "youtube_video"
        output_dir = self.config.output_root / self._safe_path_name(str(title))
        output_dir.mkdir(parents=True, exist_ok=True)
        return output_dir

    def download_audio(self) -> Path:
        audio_template = self.output_dir / f"{self.config.audio_file}.%(ext)s"
        ydl_opts = {
            "format": "bestaudio/best",
            "outtmpl": str(audio_template),
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": self.config.audio_codec,
                    "preferredquality": "0",
                }
            ],
            "quiet": self.config.quiet_download,
            "no_warnings": True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([self.config.url])

        return self.output_dir / f"{self.config.audio_file}.{self.config.audio_codec}"

    def get_captions(self) -> list[dict[str, float | str]]:
        video_id = self.extract_video_id(self.config.url)
        api = YouTubeTranscriptApi()
        transcript_list = api.list(video_id)
        languages = list(self.config.languages)

        if self.config.prefer_manual_captions:
            try:
                transcript = transcript_list.find_manually_created_transcript(languages)
            except NoTranscriptFound:
                transcript = transcript_list.find_generated_transcript(languages)
        else:
            transcript = transcript_list.find_transcript(languages)

        fetched = transcript.fetch()
        captions: list[dict[str, float | str]] = []

        for snippet in tqdm(fetched, desc="Processando legendas...", unit="segmento"):
            captions.append(
                {
                    "text": snippet.text,
                    "start": snippet.start,
                    "duration": snippet.duration,
                    "end": round(snippet.start + snippet.duration, 3),
                }
            )

        return captions

    def save_captions(self, captions: list[dict[str, float | str]]) -> Path:
        output_path = self.output_dir / self.config.captions_file
        with output_path.open("w", encoding="utf-8") as file:
            json.dump(captions, file, indent=2, ensure_ascii=False)
        return output_path

    def save_raw_text(self, captions: list[dict[str, float | str]]) -> Path:
        output_path = self.output_dir / self.config.raw_text_file
        text = " ".join(str(caption["text"]) for caption in captions)
        with output_path.open("w", encoding="utf-8") as file:
            file.write(text)
        return output_path

    def run(self, download_audio: bool = True, fetch_captions: bool = True) -> dict[str, Path]:
        outputs: dict[str, Path] = {"output_dir": self.output_dir}

        if download_audio:
            outputs["audio"] = self.download_audio()

        if fetch_captions:
            captions = self.get_captions()
            outputs["captions"] = self.save_captions(captions)
            outputs["raw_text"] = self.save_raw_text(captions)

        return outputs

    @staticmethod
    def extract_video_id(url: str) -> str:
        patterns = [
            r"(?:v=)([a-zA-Z0-9_-]{11})",
            r"(?:youtu\.be/)([a-zA-Z0-9_-]{11})",
            r"(?:embed/)([a-zA-Z0-9_-]{11})",
            r"(?:shorts/)([a-zA-Z0-9_-]{11})",
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)

        raise ValueError(f"Nao foi possivel extrair o video_id da URL: {url!r}")

    @staticmethod
    def _safe_path_name(value: str) -> str:
        sanitized = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", value).strip(" .")
        return sanitized or "youtube_video"
