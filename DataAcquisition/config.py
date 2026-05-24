from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class DataAcquisitionConfig:
    """Configuracoes externas da etapa de aquisicao.

    A ideia e concentrar aqui tudo que pode virar parametro de CLI ou variavel
    global no futuro, mantendo a classe principal livre de valores soltos.
    """

    url: str

    # Defaults equivalentes aos scripts antigos.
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
        """Pasta raiz onde as pastas por video serao criadas."""
        return self.base_dir / self.output_folder

    @property
    def info_ydl_opts(self) -> dict:
        """Opcoes usadas apenas para consultar metadados no yt-dlp."""
        return {
            "quiet": self.quiet_info,
            "skip_download": True,
            "no_warnings": True,
        }
