import os
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
from dotenv import load_dotenv
from google import genai  # ✅ nouvelle API officielle Gemini

load_dotenv()

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
LOCAL_MODEL = "distilgpt2"

# 🎯 Nouveau prompt plus clair et naturel
PROMPT_TEMPLATE = (
    "Tu es un créateur de contenu qui écrit un script captivant pour une courte vidéo YouTube ou TikTok.\n"
    "Sujet : {title}\n\n"
    "🎬 Objectif : créer un texte fluide, naturel et engageant, sans phrases de robot.\n"
    "⚠️ Ne répète pas le sujet ni d’instructions. Écris directement le script.\n"
    "Structure attendue :\n"
    "Intro (hook percutant)\n"
    "3 à 6 sections (phrases courtes, ton parlé, transitions fluides)\n"
    "Conclusion (CTA — appel à l’action)\n\n"
    "Sépare les parties par '---'. Ne mets pas d’indications techniques, juste le texte."
)


def create_script(topic, cfg=None):
    """
    Génère un script vidéo à partir d’un sujet donné.
    Utilise Gemini si disponible, sinon un modèle local (distilgpt2).
    """
    title = topic.get("title") if isinstance(topic, dict) else str(topic)
    prompt = PROMPT_TEMPLATE.format(title=title)
    gemini_model = (cfg or {}).get("gemini_model") or os.getenv("GEMINI_MODEL") or "gemini-2.0-flash"

    # 🧠 Étape 1 — Tentative avec Gemini
    if GEMINI_KEY:
        try:
            client = genai.Client(api_key=GEMINI_KEY)
            response = client.models.generate_content(
                model=gemini_model,
                contents=prompt,
                config={
                    "temperature": 0.5,
                    "max_output_tokens": 900,
                },
            )

            if hasattr(response, "text"):
                text = response.text.strip()
            else:
                text = str(response)

            # Nettoyage du texte final
            text = text.replace(PROMPT_TEMPLATE.format(title=title), "").strip()
            text = text.replace("—", "-")  # uniformise les tirets
            return text

        except Exception as e:
            print(f"⚠️ Gemini error (fallback activé) : {e}")

    # 🔄 Étape 2 — Fallback local
    try:
        print("⚙️ Utilisation du modèle local (distilgpt2)...")
        tok = AutoTokenizer.from_pretrained(LOCAL_MODEL)
        model = AutoModelForCausalLM.from_pretrained(LOCAL_MODEL)

        inputs = tok(prompt, return_tensors="pt")
        with torch.no_grad():
            output = model.generate(
                **inputs,
                max_new_tokens=400,
                do_sample=True,
                top_k=50,
                temperature=0.9,
            )
        text = tok.decode(output[0], skip_special_tokens=True)
        # Nettoyage
        text = text.replace(prompt, "").strip()
        return text

    except Exception as e:
        print(f"❌ Local fallback error : {e}")
        return (
            f"Intro : Hook sur {title}\n---\n"
            "Section 1 : Contexte\n---\n"
            "Section 2 : 3 astuces\n---\n"
            "Conclusion : CTA"
        )
