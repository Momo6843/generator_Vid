import os, requests, hashlib
from pathlib import Path
from PIL import Image, ImageDraw
def _safe_name(url):
    h = hashlib.sha256(url.encode()).hexdigest()
    ext = '.jpg'
    return h+ext
def download_images(keywords, num_images, out_dir, cfg=None):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    pexels = os.getenv('PEXELS_API_KEY') or (cfg or {}).get('pexels_api_key')
    unsplash = os.getenv('UNSPLASH_ACCESS_KEY') or (cfg or {}).get('unsplash_access_key')
    images = []; tries=0; kw_idx=0
    while len(images)<num_images and tries < num_images*6:
        k = (keywords[kw_idx % max(1,len(keywords))]) if keywords else 'placeholder'
        kw_idx+=1; tries+=1
        if pexels:
            try:
                url=f'https://api.pexels.com/v1/search?query={k}&per_page=15'
                r=requests.get(url, headers={'Authorization':pexels}, timeout=15)
                if r.ok:
                    for photo in r.json().get('photos',[]):
                        img_url = photo['src'].get('large') or photo['src'].get('original')
                        if img_url:
                            fname=_safe_name(img_url); fpath=out_dir/fname
                            if not fpath.exists():
                                try: fpath.write_bytes(requests.get(img_url,timeout=30).content)
                                except: continue
                            images.append(str(fpath)); 
                            if len(images)>=num_images: break
            except Exception as e:
                print('Pexels error:', e)
        if len(images)>=num_images: break
        if unsplash and len(images)<num_images:
            try:
                url=f'https://api.unsplash.com/search/photos?query={k}&per_page=15&client_id={unsplash}'
                r=requests.get(url, timeout=15)
                if r.ok:
                    for p in r.json().get('results',[]):
                        img_url=p['urls'].get('regular')
                        if img_url:
                            fname=_safe_name(img_url); fpath=out_dir/fname
                            if not fpath.exists():
                                try: fpath.write_bytes(requests.get(img_url,timeout=30).content)
                                except: continue
                            images.append(str(fpath))
                            if len(images)>=num_images: break
            except Exception as e:
                print('Unsplash error:', e)
    while len(images)<num_images:
        placeholder = out_dir / f'placeholder_{len(images)+1}.png'
        if not placeholder.exists():
            img = Image.new('RGB',(1280,720),(200,200,200))
            d = ImageDraw.Draw(img); d.text((50,50), f'Placeholder {len(images)+1}', fill=(0,0,0))
            img.save(placeholder)
        images.append(str(placeholder))
    images = images[:num_images]
    with open(out_dir/'index.txt','w',encoding='utf-8') as f: f.write('\n'.join(images))
    return images
