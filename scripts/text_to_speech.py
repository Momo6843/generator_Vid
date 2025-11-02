import os
from gtts import gTTS
from dotenv import load_dotenv
load_dotenv()
DEFAULT_MODEL = os.getenv("COQUI_MODEL") or "tts_models/fr/mai"

def clean_text_for_tts(text: str) -> str:
    """Nettoie le texte pour que la voix lise naturellement."""
    import re
    # Supprime les séparateurs --- ou similaires
    text = re.sub(r'-{2,}', ' ', text)
    # Supprime les symboles * (souvent issus de markdown)
    text = text.replace('*', ' ')
    # Supprime les mots 'Intro :', 'Conclusion :' au début des lignes
    text = re.sub(r'(?mi)^(intro|conclusion|section\s*\d+)\s*[:\-]?', '', text)
    # Enlève les espaces multiples
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def tts(text, out_path, cfg=None):
    """
    Génère un fichier audio à partir du texte donné.
    Essaie d'utiliser Coqui TTS si dispo, sinon fallback vers gTTS (Google Text-to-Speech).
    """
    text = clean_text_for_tts(text)
    out_dir = os.path.dirname(out_path)
    os.makedirs(out_dir, exist_ok=True)

    try:
        # Tentative avec Coqui TTS (si installé)
        from TTS.api import TTS
        model_name = (cfg or {}).get("coqui_model", DEFAULT_MODEL)
        tts_model = TTS(model_name)
        tts_model.tts_to_file(text=text, file_path=out_path)
        return out_path
    except Exception as e:
        print("Coqui TTS error:", e)
        print("→ Fallback to Google TTS (gTTS)...")

        # Fallback propre vers gTTS
        try:
            tts = gTTS(text=text, lang="fr")
            tts.save(out_path)
            return out_path
        except Exception as e2:
            print("gTTS error:", e2)
            return None
