#!/usr/bin/env python3
"""Sync helper for the guest website.

The private evaluator saves the website details (doc site/pub). A scheduled
Claude task fetches that doc and the photos, then runs this script:

  sync.py plan  <pub-file>                 -> JSON: {"changed": bool, "missing": [{"id","t"}], "sig": ...}
  sync.py add   <id> <downloaded-file> <content-type>   -> copies a photo/video into media/
  sync.py write <pub-file>                 -> writes data.json, removes media no longer used

<pub-file> may be the raw JSON or a db_get dump (one JSON object per line, possibly prefixed by a notice).
"""
import json, os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = os.path.join(ROOT, 'media')
EXT = {'image/jpeg': '.jpg', 'image/png': '.png', 'image/webp': '.webp', 'image/gif': '.gif', 'video/mp4': '.mp4', 'video/webm': '.webm', 'video/quicktime': '.mov'}

def load_pub(path):
    txt = open(path, encoding='utf-8').read()
    try:
        obj = json.loads(txt)
        return obj.get('data', obj) if 'g' not in obj else obj
    except ValueError:
        pass
    for line in txt.splitlines():
        i = line.find('{')
        if i < 0:
            continue
        try:
            obj = json.loads(line[i:])
        except ValueError:
            continue
        data = obj.get('data', obj)
        if isinstance(data, dict) and 'g' in data and 'r' in data:
            return data
    sys.exit('no website data found in ' + path)

def existing():
    os.makedirs(MEDIA, exist_ok=True)
    return {os.path.splitext(f)[0]: f for f in os.listdir(MEDIA)}

def current():
    try:
        return json.load(open(os.path.join(ROOT, 'data.json'), encoding='utf-8'))
    except (OSError, ValueError):
        return {}

def plan(path):
    pub, have, cur = load_pub(path), existing(), current()
    missing = [{'id': m['id'], 't': m.get('t', 'image')} for m in pub['g'].get('media', []) if m['id'] not in have]
    changed = bool(missing) or cur.get('sig') != pub.get('sig') or cur.get('on') != pub.get('on') or cur.get('r', {}).get('start') != pub.get('r', {}).get('start')
    print(json.dumps({'changed': changed, 'missing': missing, 'sig': pub.get('sig'), 'on': pub.get('on')}))

def add(mid, src, ctype):
    if not all(c.isalnum() or c in '-_' for c in mid):
        sys.exit('bad id')
    ext = EXT.get(ctype.split(';')[0].strip().lower())
    if not ext:
        sys.exit('unsupported type ' + ctype)
    os.makedirs(MEDIA, exist_ok=True)
    shutil.copyfile(src, os.path.join(MEDIA, mid + ext))
    print('added', mid + ext)

def write(path):
    pub, have = load_pub(path), existing()
    keep = set()
    media = []
    for m in pub['g'].get('media', []):
        f = have.get(m['id'])
        if not f:
            print('skipping missing media', m['id'], file=sys.stderr)
            continue
        keep.add(f)
        media.append({'id': m['id'], 't': m.get('t', 'image'), 'c': m.get('c', ''), 'src': 'media/' + f})
    pub['g']['media'] = media
    with open(os.path.join(ROOT, 'data.json'), 'w', encoding='utf-8') as fh:
        json.dump(pub, fh, ensure_ascii=False, separators=(',', ':'))
    for f in os.listdir(MEDIA):
        if f not in keep and f != '.gitkeep':
            os.remove(os.path.join(MEDIA, f))
    print(json.dumps({'written': True, 'media': len(media), 'sig': pub.get('sig'), 'on': pub.get('on')}))

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'plan': plan(sys.argv[2])
    elif cmd == 'add': add(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == 'write': write(sys.argv[2])
    else: sys.exit(__doc__)
