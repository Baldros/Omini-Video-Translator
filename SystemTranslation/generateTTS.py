
from Translation import translate_text, read_data
from TTSModel import generate_tts
from tqdm import tqdm
import re

input_file = r"E:\Video-Translator-Project\Data\Basta apagar as redes sociais e ver o que acontece\raw_text.txt"
folder_ref_audio = r"E:\Video-Translator-Project\Data\Basta apagar as redes sociais e ver o que acontece\audio.mp3"
raw_text = read_data(input_file)
texts = re.split(r'(?<=[.?!])\s*', raw_text)

full_transcription = ""
print("Iniciando tradução...")
for segment in tqdm(texts, desc="Translating segments"):
    translation = translate_text(segment)
    full_transcription += translation + " "

print("Gerando audio...")
generate_tts(
    text=full_transcription,
    output_folder=r"E:\Video-Translator-Project\Data\Basta apagar as redes sociais e ver o que acontece",
    folder_ref_audio=folder_ref_audio,
    name="translated_audio.wav",
    language="en",
)