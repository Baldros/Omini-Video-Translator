"""
Sistema de Tradução
"""
import re
from tqdm import tqdm
from deep_translator import GoogleTranslator

def read_data(file_path: str) -> str:
    """Lê o conteúdo de um arquivo de texto."""
    with open(file_path, 'r', encoding='utf-8') as file:
        return file.read()


def translate_text(text: str, source: str = "auto", target: str = "en") -> str:
    """Traduz o texto usando o Google Translator."""
    return GoogleTranslator(source=source, target=target).translate(text)


if __name__ == "__main__":
    input_file = input("Insira o path do raw data: ")
    raw_text = read_data(input_file)
    texts = re.split(r'(?<=[.?!])\s*', raw_text)

    full_transcription = ""
    for segment in tqdm(texts, desc="Translating segments"):
        translation = translate_text(segment)
        full_transcription += translation + " "