from pathlib import Path
import json
def upload_video(output_dir, cfg=None):
    out = Path(output_dir)
    video_y = out / 'video_16_9.mp4'
    video_t = out / 'video_9_16.mp4'
    meta = json.loads((out / 'metadata.json').read_text(encoding='utf-8')) if (out / 'metadata.json').exists() else {}
    print('READY TO UPLOAD (placeholder):', video_y.exists(), video_t.exists(), meta)
