"""Stop recordings, photos, personal paths and large files from entering the repository. Run by CI and npm test."""
import io, re, subprocess, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MEDIA = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.heic', '.dng', '.mp4', '.mov', '.avi', '.mkv', '.webm', '.mp3', '.m4a', '.wav', '.zip', '.7z', '.rar', '.pdf', '.psd', '.blend', '.glb'}
# Every picture here was checked for people, number plates and readable notices.
CHECKED = {'src/game/preview.jpg'} | {f'assets/textures/{n}' for n in (
    'brick.jpg', 'concrete.jpg', 'grass.jpg', 'plaster.jpg', 'prints.jpg', 'relief_tint.png', 'slate.jpg', 'stone.jpg', 'tarmac.jpg')}
LIMIT = 1_500_000
PERSONAL = re.compile(rb'[A-Za-z]:[\\/]+Users[\\/]+\w|/home/\w+/|/Users/\w+/|gh[pousr]_\w{30}|-----BEGIN [A-Z ]*PRIVATE KEY')


def problems(name, data):
    ending = Path(name).suffix.lower()
    if ending in MEDIA and name not in CHECKED:
        yield 'media file that is not on the checked list in tools/check_files.py'
    if len(data) > LIMIT:
        yield f'{len(data):,} bytes, the limit is {LIMIT:,}'
    if name in CHECKED and Image.open(io.BytesIO(data)).getexif():
        yield 'picture holds camera details, which can include a location'
    if ending not in MEDIA and PERSONAL.search(data):
        yield 'holds a personal folder path or a secret'


def main():
    listed = subprocess.run(['git', 'ls-files', '-z'], cwd=ROOT, capture_output=True, check=True).stdout.decode().split('\0')
    names = [n for n in listed if n and (ROOT / n).is_file()]
    bad = [f'{n}: {p}' for n in names for p in problems(n, (ROOT / n).read_bytes())]
    print('\n'.join(bad) if bad else f'{len(names)} files checked, nothing private or oversized')
    return bool(bad)


if __name__ == '__main__':
    sys.exit(main())
