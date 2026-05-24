from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class DataAcquisitionConfig:
    url: str
    base_dir: Path = field(default_factory=lambda: Path(__file__).resolve().parents[1])
    output_folder: str = "Data"
    captions_file: str = "output_captions.json"
    raw_text_file: str = "raw_text.txt"
    audio_file: str = "audio"
    audio_codec: str = "mp3"
    languages: tuple[str, ...] = ("pt",)
    prefer_manual_captions: bool = True
    quiet_info: bool = True
    quiet_download: bool = False

    @property
    def output_root(self) -> Path:
        return self.base_dir / self.output_folder

    @property
    def info_ydl_opts(self) -> dict:
        return {
            "quiet": self.quiet_info,
            "skip_download": True,
            "no_warnings": True,
        }
