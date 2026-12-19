"""Extract only the two retail PAKs from the split Quake 1.01 LHA installer."""
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def inspect(pak):
    size = pak.stat().st_size
    with pak.open('rb') as stream:
        magic, offset, length = struct.unpack('<4sII', stream.read(12))
        if magic != b'PACK' or length % 64 or offset + length > size:
            raise ValueError(f'Ungültiges Archiv: {pak}')
        stream.seek(offset)
        entries = set()
        for name, start, count in struct.iter_unpack('<56sII', stream.read(length)):
            if start + count > size:
                raise ValueError(f'Ungültiger Eintrag in {pak}')
            entries.add(name.split(b'\0')[0].decode('ascii').lower())
    print(f'{pak.name}: {size:,} Bytes, {len(entries)} Dateien')
    return entries


def extract(source):
    lha = shutil.which('lhasa') or shutil.which('lha')
    if not lha:
        sys.exit('Bitte lhasa installieren: sudo apt install lhasa')
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        archive = Path(tmp) / 'quake.exe'
        with archive.open('wb') as out:
            for part in ('Q101_INT.1', 'Q101_INT.2'):
                with (source / part).open('rb') as fragment:
                    shutil.copyfileobj(fragment, out)
        names = ['id1/pak0.pak', 'id1/pak1.pak']
        subprocess.run([lha, 'xq', archive, *names], cwd=tmp, check=True)
        files = [Path(tmp) / name for name in names]
        entries = inspect(files[0]) | inspect(files[1])
        required = {'progs.dat', 'gfx/pop.lmp', 'maps/start.bsp', 'maps/end.bsp'}
        required.update(f'maps/e{i}m1.bsp' for i in range(1, 5))
        if not required <= entries:
            raise ValueError(f'Unvollständige Spieldaten: {required - entries}')
        print('Karten:', ' '.join(sorted(n[5:-4] for n in entries if n.startswith('maps/') and n.endswith('.bsp'))))
        (ROOT / 'id1').mkdir(exist_ok=True)
        for file in files:
            file.replace(ROOT / 'id1' / file.name)


if __name__ == '__main__':
    extract(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / 'Quake101')
