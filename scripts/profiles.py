"""Validation et construction de l'index des profils de couleur Stellio (stdlib uniquement)."""
import datetime
import hashlib
import json
import os
import re
import sys

HEX = re.compile(r'^#[0-9A-F]{6}$')
MATERIAL = re.compile(r'^[A-Za-z0-9+\- ]{1,16}$')
AUTHOR = re.compile(r'^[\w .\-]{2,24}$')
OWNER = re.compile(r'^[0-9a-f]{64}$')
PROFILE_ID = re.compile(r'^[0-9a-f]{12}$')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def plain(value, limit):
    text = re.sub(r'[\x00-\x1f\x7f<>`]', ' ', str(value if value is not None else ''))
    return re.sub(r'\s+', ' ', text).strip()[:limit]


def num(value, lo, hi):
    try:
        n = float(value)
    except (TypeError, ValueError):
        return None
    return n if lo <= n <= hi else None


def clean_profile(data):
    if not isinstance(data, dict):
        raise ValueError('profil invalide')
    name = plain(data.get('name'), 60)
    if len(name) < 2:
        raise ValueError('nom trop court')
    color = str(data.get('color') or '').upper()
    if not HEX.match(color):
        raise ValueError('couleur invalide')
    material = plain(data.get('material') or 'PLA', 16)
    if not MATERIAL.match(material):
        raise ValueError('matière invalide')
    author = plain(data.get('author'), 24)
    if not AUTHOR.match(author):
        raise ValueError('pseudo invalide')
    mix_in = data.get('mix')
    if not isinstance(mix_in, list) or not 1 <= len(mix_in) <= 4:
        raise ValueError('mélange invalide')
    mix = []
    for part in mix_in:
        if not isinstance(part, dict):
            raise ValueError('composant invalide')
        c = str(part.get('color') or '').upper()
        pct = num(part.get('pct'), 1, 100)
        if not HEX.match(c) or pct is None:
            raise ValueError('composant invalide')
        pm = plain(part.get('material') or material, 16)
        mix.append({'name': plain(part.get('name'), 60) or c, 'brand': plain(part.get('brand'), 40),
                    'material': pm if MATERIAL.match(pm) else material, 'color': c, 'pct': int(round(pct))})
    if sum(p['pct'] for p in mix) != 100:
        raise ValueError('les parts doivent faire 100 %')
    out = {'v': 1, 'name': name, 'brand': plain(data.get('brand'), 40), 'material': material, 'color': color,
           'diameter': 1.75, 'mix': mix, 'note': plain(data.get('note'), 300), 'author': author}
    dia = num(data.get('diameter'), 1.0, 3.5)
    if dia is not None:
        out['diameter'] = round(dia, 2)
    temps = data.get('temps') if isinstance(data.get('temps'), dict) else {}
    nozzle, bed = num(temps.get('nozzle'), 150, 450), num(temps.get('bed'), 0, 150)
    if nozzle is not None or bed is not None:
        out['temps'] = {k: int(v) for k, v in (('nozzle', nozzle), ('bed', bed)) if v is not None}
    owner = str(data.get('owner') or '').lower()
    if OWNER.match(owner):
        out['owner'] = owner
    key = json.dumps([out['name'].lower(), out['color'], [(p['color'], p['pct']) for p in mix]], separators=(',', ':'))
    out['id'] = hashlib.sha1(key.encode('utf-8')).hexdigest()[:12]
    return out


def slug(profile):
    base = re.sub(r'[^a-z0-9]+', '-', profile['name'].lower().encode('ascii', 'ignore').decode()).strip('-')[:40] or 'couleur'
    return f"{base}-{profile['id'][:8]}"


def extract_json(body):
    m = re.search(r'```json\s*(\{.*?\})\s*```', body or '', re.S)
    if not m:
        raise ValueError('bloc JSON introuvable')
    if len(m.group(1)) > 8000:
        raise ValueError('bloc JSON trop long')
    try:
        return json.loads(m.group(1))
    except ValueError as exc:
        raise ValueError('JSON illisible') from exc


def write_profile(profile, root=ROOT, today=None, limit=None):
    folder = os.path.join(root, 'profiles')
    os.makedirs(folder, exist_ok=True)
    files = [f for f in os.listdir(folder) if f.endswith('.json')]
    for fname in files:
        if fname.endswith(f"-{profile['id'][:8]}.json"):
            return fname, False
    if limit is not None and len(files) >= limit:
        raise ValueError('catalogue plein, réessaie plus tard')
    stored = dict(profile)
    stored['added'] = today or datetime.date.today().isoformat()
    fname = slug(profile) + '.json'
    with open(os.path.join(folder, fname), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(stored, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write('\n')
    return fname, True


def delete_profile(profile_id, root=ROOT):
    if not PROFILE_ID.match(str(profile_id or '')):
        raise ValueError('identifiant invalide')
    folder = os.path.join(root, 'profiles')
    removed = []
    for fname in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if not fname.endswith('.json'):
            continue
        path = os.path.join(folder, fname)
        try:
            with open(path, encoding='utf-8') as fh:
                data = json.load(fh)
        except (ValueError, OSError):
            continue
        if isinstance(data, dict) and data.get('id') == profile_id:
            os.remove(path)
            removed.append(fname)
    return removed


def build_index(root=ROOT):
    folder = os.path.join(root, 'profiles')
    items, errors = [], []
    for fname in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if not fname.endswith('.json'):
            continue
        try:
            with open(os.path.join(folder, fname), encoding='utf-8') as fh:
                raw = json.load(fh)
            clean = clean_profile(raw)
            clean['added'] = str(raw.get('added') or '')[:10]
            items.append(clean)
        except (ValueError, OSError) as exc:
            errors.append(f'{fname}: {exc}')
    items.sort(key=lambda p: (p['added'], p['id']), reverse=True)
    text = json.dumps({'v': 1, 'profiles': items}, ensure_ascii=False, indent=1) + '\n'
    os.makedirs(os.path.join(root, 'docs'), exist_ok=True)
    for dest in (os.path.join(root, 'index.json'), os.path.join(root, 'docs', 'index.json')):
        with open(dest, 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text)
    return len(items), errors


def main(argv):
    cmd = argv[1] if len(argv) > 1 else 'build'
    if cmd == 'build':
        count, errors = build_index()
        for e in errors:
            print('ERREUR', e)
        print(f'{count} profil(s) dans l\'index')
        return 1 if errors else 0
    if cmd == 'issue':
        body = os.environ.get('ISSUE_BODY', '')
        try:
            profile = clean_profile(extract_json(body))
            fname, created = write_profile(profile, limit=int(os.environ.get('MAX_PROFILES') or 2000))
        except ValueError as exc:
            print(f'REFUSE {exc}')
            return 2
        count, errors = build_index()
        print(('CREE ' if created else 'EXISTE ') + fname)
        return 1 if errors else 0
    if cmd == 'delete':
        body = os.environ.get('ISSUE_BODY', '')
        try:
            target = extract_json(body)
            removed = delete_profile(target.get('id') if isinstance(target, dict) else None)
        except ValueError as exc:
            print(f'REFUSE {exc}')
            return 2
        if not removed:
            print('ABSENT profil introuvable')
            return 3
        count, errors = build_index()
        print('SUPPRIME ' + ' '.join(removed))
        return 1 if errors else 0
    print('usage: profiles.py build | issue | delete')
    return 64


if __name__ == '__main__':
    sys.exit(main(sys.argv))
