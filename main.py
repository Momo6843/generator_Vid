#!/usr/bin/env python3
"""
Main runner for youtube_auto_ai (python-only, no Airflow).
Requirements: set GEMINI_API_KEY in env to use Gemini (google-genai SDK).
Usage: python main.py --mode auto
"""
import os, argparse, json
from scripts.get_topics import fetch_topics
from scripts.generate_script import create_script
from scripts.analyze_script_scenes import analyze_script
from scripts.fetch_images import download_images
from scripts.text_to_speech import tts
from scripts.assemble_video import create_video
from scripts.generate_metadata import create_metadata

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")
IMAGES_DIR = os.path.join(DATA_DIR, "images")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs", "videos")

os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

def run(mode='auto'):
    topic = fetch_topics(mode)
    print("[+] Topic:", topic)
    script = create_script(topic, {})
    print("[+] Script generated (snippet):", script[:300].replace('\\n',' ') )
    num_images, keywords, scenes = analyze_script(script, {})
    print(f"[+] Scenes: {len(scenes)}, Images requested: {num_images}, Keywords: {keywords}")
    images = download_images(keywords, num_images, IMAGES_DIR, {})
    print(f"[+] Downloaded {len(images)} images")
    audio_path = os.path.join(OUTPUT_DIR, "audio.mp3")
    print(script)
    tts(script, audio_path, {})
    print("[+] Generated audio:", audio_path)
    # assemble both formats (function creates both)
    create_video(images, audio_path, OUTPUT_DIR, scenes, {})
    meta = create_metadata(topic, script, OUTPUT_DIR, {})
    print("[+] Video(s) and metadata generated in", OUTPUT_DIR)
    print(json.dumps(meta, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['auto','manual'], default='auto')
    args = parser.parse_args()
    run(args.mode)
