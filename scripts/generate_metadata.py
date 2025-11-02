import json
from pathlib import Path
def create_metadata(topic, script, output_dir, cfg=None):
    out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    title_core = topic.get('title') if isinstance(topic, dict) else str(topic)
    title = f"{title_core} — astuces rapides"
    desc = (script.strip()[:800] + '\n\n' + 'Vidéo générée automatiquement.') if script else title
    tags = ['#astuce','#conseil']
    if isinstance(topic, dict):
        t0 = ''.join(topic.get('title','').split()[:1])
        if t0: tags.append('#'+t0)
    meta = {'title':title,'description':desc,'hashtags':tags}
    with open(out/'metadata.json','w',encoding='utf-8') as f: json.dump(meta,f,ensure_ascii=False,indent=2)
    return meta
