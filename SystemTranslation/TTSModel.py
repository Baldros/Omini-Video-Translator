import os
import torch
from omnivoice import OmniVoice
import soundfile as sf 


def generate_tts(
        text, output_folder, name:str = "output",
        language:str = "en",
        model:str =  "k2-fsa/OmniVoice",
        folder_ref_audio:str = None
        ):
    """Gera um arquivo de áudio a partir do texto usando o modelo TTS."""

    tts_model = OmniVoice.from_pretrained(
            model,
            device_map= "cuda" if torch.cuda.is_available() else "cpu",
            dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
        )
    
    audio = tts_model.generate(
        text=text,
        language=language,
        ref_audio = folder_ref_audio,
    )
    
    output_path = os.path.join(output_folder, f"{name}.wav")
    sf.write(output_path, audio[0], tts_model.sampling_rate)
    print(f"Saved: {output_path}")

