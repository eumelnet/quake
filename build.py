"""Build a static client from a pinned WebQuake revision, without game data."""
import hashlib
import io
from pathlib import Path
import shutil
import tarfile
import urllib.request

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
REV = '917617ffdfe42fa9dca41bf1762f16a2e71f2d7b'
SHA = 'ebcd63f908b4dd852deb9f5cfcc22ae968252d8d959e63e28621c68d63de722a'


def build():
    url = f'https://codeload.github.com/Triang3l/WebQuake/tar.gz/{REV}'
    with urllib.request.urlopen(url, timeout=60) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError('Unerwartete WebQuake-Prüfsumme')
    (DIST / 'WebQuake').mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data)) as source:
        prefix = f'WebQuake-{REV}/Client/'
        for member in source:
            if member.name.startswith(prefix + 'WebQuake/') and member.name.endswith('.js'):
                target = DIST / 'WebQuake' / Path(member.name).name
                code = source.extractfile(member).read()
                if target.name == 'S.js':
                    # Modern HTMLAudioElement.play() rejects when Quake reuses a channel.
                    code = b'// Modified 2026-12-19: handle interrupted audio playback.\n' + code.replace(
                        b'.audio.play();', b'.audio.play().catch(function(e) { if (e.name !== "AbortError") console.warn(e); });')
                target.write_bytes(code)
        (DIST / 'GNU.md').write_bytes(source.extractfile(f'WebQuake-{REV}/GNU.md').read())
        page = source.extractfile(prefix + 'index.htm').read().decode()
    # Keep the original script order, WebGL shaders and end screens.
    page = page.replace('<body style="cursor: none;">', '<body>')
    page = page.replace('<span id="progress">Starting Quake...</span>', (ROOT / 'launcher.html').read_text())
    page = page.replace('</body>', '<script src="game.js"></script></body>')
    shutil.copy(ROOT / 'game.js', DIST)
    (DIST / 'index.html').write_text(page)


if __name__ == '__main__':
    build()
