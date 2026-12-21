"""Package or verify the exact static files allowed on GitHub Pages."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

FILES = ('index.html', 'viewer.html', 'terrain3d.html', 'data.ndjson', 'grid.json', 'export.json', 'NOTICE.txt', 'WIZMAP-LICENSE.txt')


def pack(source, archive):
    source, archive = Path(source), Path(archive)
    for name in FILES:
        path = source / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f'Missing file or symlink: {path}')
    archive.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive, 'w', compression=ZIP_DEFLATED) as bundle:
        for name in FILES:
            bundle.write(source / name, name)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix('.sha256').write_text(digest + '\n')
    print(f'{archive}: SHA256 {digest}')


def unpack(archive, destination, expected_sha256):
    archive, destination = Path(archive), Path(destination)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != expected_sha256:
        raise ValueError('Bundle SHA256 does not match the reviewed artifact')
    with ZipFile(archive) as bundle:
        if sorted(bundle.namelist()) != sorted(FILES):
            raise ValueError('Bundle must contain exactly the allowlisted static files')
        if destination.exists() and any(destination.iterdir()):
            raise ValueError('Destination must be empty')
        destination.mkdir(parents=True, exist_ok=True)
        for name in FILES:
            (destination / name).write_bytes(bundle.read(name))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    p = commands.add_parser('pack')
    p.add_argument('--source', default='outputs/wizmap')
    p.add_argument('--archive', default='outputs/wizmap-pages.zip')
    p = commands.add_parser('unpack')
    p.add_argument('--archive', required=True)
    p.add_argument('--destination', required=True)
    p.add_argument('--sha256', required=True)
    args = parser.parse_args()
    if args.command == 'pack':
        pack(args.source, args.archive)
    else:
        unpack(args.archive, args.destination, args.sha256)
