from __future__ import annotations

import argparse
import sys
from pathlib import Path

from youtube_transcript_api._errors import (
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
)

if __package__:
    from .acquisition import DataAcquisition
    from .config import DataAcquisitionConfig
else:
    # Permite rodar tanto com `python -m DataAcquisition.main` quanto pelo
    # caminho direto do arquivo: `python DataAcquisition/main.py`.
    sys.path.append(str(Path(__file__).resolve().parents[1]))
    from DataAcquisition.acquisition import DataAcquisition
    from DataAcquisition.config import DataAcquisitionConfig


def build_parser() -> argparse.ArgumentParser:
    """Define a interface de linha de comando da etapa de aquisicao."""
    parser = argparse.ArgumentParser(
        description="Acquire YouTube audio and captions for the video translation pipeline."
    )
    parser.add_argument("url", help="YouTube video URL.")
    parser.add_argument("--folder", default="Data", help="Output folder. Default: Data.")
    parser.add_argument(
        "--captions-file",
        default="output_captions.json",
        help="Captions JSON filename. Default: output_captions.json.",
    )
    parser.add_argument(
        "--raw-text-file",
        default="raw_text.txt",
        help="Raw transcript text filename. Default: raw_text.txt.",
    )
    parser.add_argument(
        "--audio-file",
        default="audio",
        help="Audio filename without extension. Default: audio.",
    )
    parser.add_argument(
        "--audio-codec",
        default="mp3",
        help="Audio codec used by yt-dlp/ffmpeg. Default: mp3.",
    )
    parser.add_argument(
        "--languages",
        nargs="+",
        default=["pt"],
        help="Caption languages in preference order. Default: pt.",
    )
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Project base directory. Default: repository root.",
    )
    parser.add_argument(
        "--skip-audio",
        action="store_true",
        help="Do not download audio.",
    )
    parser.add_argument(
        "--skip-captions",
        action="store_true",
        help="Do not fetch captions.",
    )
    parser.add_argument(
        "--prefer-generated-captions",
        action="store_true",
        help="Use the transcript API default lookup instead of preferring manual captions.",
    )
    parser.add_argument(
        "--quiet-download",
        action="store_true",
        help="Hide yt-dlp download progress.",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()

    # A main traduz argumentos de CLI para configuracao. A regra de negocio
    # fica na classe DataAcquisition.
    config = DataAcquisitionConfig(
        url=args.url,
        base_dir=args.base_dir,
        output_folder=args.folder,
        captions_file=args.captions_file,
        raw_text_file=args.raw_text_file,
        audio_file=args.audio_file,
        audio_codec=args.audio_codec,
        languages=tuple(args.languages),
        prefer_manual_captions=not args.prefer_generated_captions,
        quiet_download=args.quiet_download,
    )

    acquisition = DataAcquisition(config)

    try:
        # Os flags skip permitem testar audio e legenda separadamente.
        outputs = acquisition.run(
            download_audio=not args.skip_audio,
            fetch_captions=not args.skip_captions,
        )
    except (VideoUnavailable, TranscriptsDisabled, NoTranscriptFound, ValueError) as exc:
        print(f"Erro: {exc}")
        return 1

    print("\nArquivos gerados:")
    for name, path in outputs.items():
        print(f"- {name}: {path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
