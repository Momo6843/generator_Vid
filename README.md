# youtube_auto_ai (python-only)

This project is a CPU-friendly pipeline to generate YouTube & TikTok videos using Gemini (optional) for text and scene analysis, Coqui TTS for audio and MoviePy for video assembly.

Usage:
1. Create virtualenv & install requirements: `pip install -r requirements.txt`
2. Export your Gemini API key: `export GEMINI_API_KEY="YOUR_KEY"`
3. Run: `python main.py --mode manual` (or `--mode auto`)

Notes:
- If GEMINI_API_KEY is not set, code falls back to local lightweight generation (distilgpt2) and heuristics.
- The script generates both 16:9 (YouTube) and 9:16 (TikTok) outputs in outputs/videos/.
- Do NOT commit API keys.
