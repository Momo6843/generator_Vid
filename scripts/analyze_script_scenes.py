import os
import re
import json
from dotenv import load_dotenv
from google import genai  # ✅ nouvelle API officielle Google Gemini

load_dotenv()

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
PROMPT = """Tu es une IA qui analyse un script de vidéo courte et retourne un JSON strict avec :
{
  "scenes": [ { "title": "...", "text": "...", "suggested_images": 1, "keywords": ["..."] } ],
  "total_images": int,
  "global_keywords": ["..."]
}
Réponds uniquement en JSON, sans texte additionnel.
Script :
"""

DEFAULT_MAX_IMAGES = 12


def analyze_script(script, cfg=None):
    """
    Analyse un script vidéo pour extraire les scènes, mots-clés et images suggérées.
    """
    gemini_model = (cfg or {}).get("gemini_model") or os.getenv("GEMINI_MODEL") or "gemini-2.0-flash"
    max_images = (cfg or {}).get("max_images_per_video", DEFAULT_MAX_IMAGES)

    # ✅ Utilisation de Gemini si possible
    if GEMINI_KEY:
        try:
            client = genai.Client(api_key=GEMINI_KEY)
            prompt = PROMPT + script

            response = client.models.generate_content(
                model=gemini_model,
                contents=prompt,
                config={
                    "temperature": 0.4,
                    "max_output_tokens": 800,
                },
            )

            raw = response.text or ""
            m = re.search(r'(\{\s*"scenes"[\s\S]*\})', raw)
            json_text = m.group(1) if m else raw
            parsed = json.loads(json_text)

            scenes = parsed.get("scenes", [])
            total = min(
                parsed.get("total_images", sum(s.get("suggested_images", 1) for s in scenes)),
                max_images,
            )
            return total, parsed.get("global_keywords", []), scenes

        except Exception as e:
            print("Gemini analyze error:", e)

    # 🔄 Fallback local si Gemini échoue
    parts = [p.strip() for p in re.split(r"-{3,}|\n\n+", script) if p.strip()]
    scenes = []
    keywords = set()

    for p in parts:
        words = re.findall(r"\b[\w']{4,}\b", p.lower())
        freq = {}
        for w in words:
            freq[w] = freq.get(w, 0) + 1
        top = [w for w, _ in sorted(freq.items(), key=lambda x: -x[1])[:3]]
        keywords.update(top)
        suggested = 1 if len(p.split()) < 50 else 2 if len(p.split()) < 140 else 3
        scenes.append({
            "title": p.splitlines()[0][:80],
            "text": p[:300],
            "suggested_images": suggested,
            "keywords": top,
        })

    total = min(sum(s["suggested_images"] for s in scenes), max_images)
    return total, list(keywords), scenes
