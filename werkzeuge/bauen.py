"""Baut den HeLP Manager.

    python3 werkzeuge/bauen.py                 # Live nach _site/
    python3 werkzeuge/bauen.py --beta          # Beta nach _site/beta/
    python3 werkzeuge/bauen.py --ziel ORDNER   # anderer Zielordner (so baut GitHub)

Live: https://jaenes.github.io/help-manager/  ·  Beta: https://jaenes.github.io/help-manager/beta/
Die Anmeldung kommt von HeLP Desk (gleiche Adresse jaenes.github.io): Live nutzt /help-editor/, Beta /help-editor/beta/.
"""
import argparse, hashlib, json, os, re, shutil, subprocess

basis = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
wz = os.path.join(basis, 'werkzeuge')
ap = argparse.ArgumentParser()
ap.add_argument('--beta', action='store_true')
ap.add_argument('--ziel')
ap.add_argument('--desk', help='Adresse von HeLP Desk (Anmeldung), z. B. /web-app/ beim lokalen Testen')
arg = ap.parse_args()
kanal = 'beta' if arg.beta else 'live'
ziel = os.path.abspath(arg.ziel) if arg.ziel else os.path.join(basis, '_site', *(['beta'] if arg.beta else []))
desk = arg.desk or ('/help-editor/beta/' if arg.beta else '/help-editor/')
os.makedirs(os.path.join(ziel, 'icons'), exist_ok=True)

with open(os.path.join(basis, 'HeLP-Manager.html'), encoding='utf-8') as f:
    seite = f.read()
titel = '<title>HeLP Manager</title>'
assert titel in seite
with open(os.path.join(wz, 'manifest.webmanifest'), encoding='utf-8') as f:
    manifest = json.load(f)
# Eindeutige App-Kennung: Chrome löst "id" gegen den Ursprung auf (jaenes.github.io), nicht gegen den Ordner –
# mit "./" hielte Chrome den Manager für dieselbe App wie HeLP Desk und böte ein „Update“ von HeLP Desk an.
manifest['id'] = '/help-manager/beta/' if arg.beta else '/help-manager/'
if arg.beta:
    manifest['name'] = 'HeLP Manager Beta'
    manifest['short_name'] = 'Manager Beta'
manifest_txt = json.dumps(manifest, ensure_ascii=False, indent=2) + '\n'
with open(os.path.join(ziel, 'manifest.webmanifest'), 'w', encoding='utf-8') as f:
    f.write(manifest_txt)
icons = os.path.join(wz, 'icons-beta' if arg.beta else 'icons')
for n in sorted(os.listdir(icons)):
    shutil.copyfile(os.path.join(icons, n), os.path.join(ziel, 'icons', n))
for n in ('logo.png', 'karte-hintergrund.jpg', 'schullogo.png'):
    shutil.copyfile(os.path.join(wz, n), os.path.join(ziel, n))
# Neuigkeiten für „Was ist neu?“ aus den Commit-Nachrichten (nur Änderungen an der App, ohne Merges und „intern:“)
def neuigkeiten_lesen(anzahl=60):
    # GitHub holt nur den letzten Commit (flache Kopie) – dann die ganze Geschichte nachladen
    try:
        if subprocess.run(['git', '-C', basis, 'rev-parse', '--is-shallow-repository'], capture_output=True, text=True).stdout.strip() == 'true':
            subprocess.run(['git', '-C', basis, 'fetch', '--unshallow', '--quiet'], capture_output=True, text=True, timeout=120)
        aus = subprocess.run(['git', '-C', basis, 'log', '--no-merges', f'-n{anzahl * 2}', '--format=%H%x1f%cs%x1f%s', '--',
                              'HeLP-Manager.html', 'werkzeuge/icons', 'werkzeuge/karte-hintergrund.jpg', 'werkzeuge/schullogo.png'],
                             capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    liste = []
    for zeile in aus.splitlines():
        teile = zeile.split('\x1f')
        if len(teile) != 3 or re.match(r'\s*\[?intern\b', teile[2], re.I):
            continue
        text = re.sub(r'^\s*HeLP Manager:\s*', '', teile[2]).strip()
        liste.append({'id': teile[0][:10], 'datum': teile[1], 'text': text})
    return liste[:anzahl]

neuigkeiten = neuigkeiten_lesen()
with open(os.path.join(ziel, 'neuigkeiten.json'), 'w', encoding='utf-8') as f:
    f.write(json.dumps(neuigkeiten, ensure_ascii=False, indent=1) + '\n')
neu_meta = '<script type="application/json" id="help-neuigkeiten">' + json.dumps(neuigkeiten, ensure_ascii=False).replace('</', '<\\/') + '</script>'
version = hashlib.sha256((seite + manifest_txt + kanal + desk + neu_meta).encode('utf-8')).hexdigest()[:12]
metas = ['<meta name="help-webapp" content="1">', f'<meta name="help-kanal" content="{kanal}">',
         f'<meta name="help-desk" content="{desk}">', f'<meta name="help-version" content="{version}">', neu_meta]
# Manifest mit Version in der Adresse: GitHub Pages lässt Dateien 10 Minuten im Browser-Cache – sonst sähe Chrome nach einer Änderung noch das alte.
assert 'href="manifest.webmanifest"' in seite
seite = seite.replace('href="manifest.webmanifest"', f'href="manifest.webmanifest?v={version}"', 1)
with open(os.path.join(ziel, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(seite.replace(titel, titel + '\n' + '\n'.join(metas), 1))
with open(os.path.join(wz, 'sw.js'), encoding='utf-8') as f:
    sw = f.read().replace('__VERSION__', version).replace('__KANAL__', kanal)
with open(os.path.join(ziel, 'sw.js'), 'w', encoding='utf-8') as f:
    f.write(sw)
print(f'HeLP Manager ({kanal}) gebaut nach {os.path.relpath(ziel, basis)}, Version {version}, {len(neuigkeiten)} Neuigkeiten, Anmeldung über {desk}')
