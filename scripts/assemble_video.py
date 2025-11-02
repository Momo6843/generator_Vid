# Ancien :
# from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips

# Nouveau :
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips

from moviepy.video.fx.all import crop



import os
from pathlib import Path
def create_video(image_paths, audio_path, output_dir, scenes, cfg=None):
    output_dir = Path(output_dir); output_dir.mkdir(parents=True, exist_ok=True)
    images = list(image_paths)
    if not images: raise RuntimeError('No images')
    audio = AudioFileClip(audio_path) if audio_path and os.path.exists(audio_path) else None
    audiolen = audio.duration if audio else None
    n_imgs = len(images); min_dur = (cfg or {}).get('min_image_duration',2.0)
    per_img = max(audiolen/n_imgs, min_dur) if audiolen else min_dur
    clips = []
    for img in images:
        c = ImageClip(img).set_duration(per_img).resize(width=1280)
        clips.append(c)
    final = concatenate_videoclips(clips, method='compose')
    if audio:
        audio = audio.subclip(0, final.duration)
        final = final.set_audio(audio)
    youtube_path = output_dir / 'video_16_9.mp4'
    tiktok_path = output_dir / 'video_9_16.mp4'
    final.write_videofile(str(youtube_path), fps=24, codec='libx264', audio_codec='aac', threads=0)
    vert = final.resize(height=1920)
    vert = crop(vert, width=1080, height=1920, x_center=vert.w/2, y_center=vert.h/2)
    vert.write_videofile(str(tiktok_path), fps=24, codec='libx264', audio_codec='aac', threads=0)
    return str(youtube_path), str(tiktok_path)
