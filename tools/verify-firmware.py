"""Verify a local HDMI image against its versioned repository checksum."""
import argparse
import hashlib
from pathlib import Path
import re

FIRMWARE = Path(__file__).resolve().parents[1] / 'firmware'


def checksum(name, root=FIRMWARE):
    matches = []
    for manifest in sorted(root.glob('v*/SHA256SUMS')):
        for line in manifest.read_text(encoding='utf-8').splitlines():
            digest, filename = line.split()
            if filename == name:
                if not re.fullmatch('[0-9a-f]{64}', digest):
                    raise ValueError(f'Invalid checksum in {manifest}')
                matches.append(digest)
    if len(matches) != 1:
        raise ValueError('Expected exactly one matching image. Check the filename and repository version.')
    return matches[0]


def verify(path, expected):
    if not path.is_file():
        return False
    with path.open('rb') as image:
        header = image.read(4)
        if header != b'RKFW':
            return False
        digest = hashlib.sha256(header)
        for block in iter(lambda: image.read(1024 * 1024), b''):
            digest.update(block)
        return digest.hexdigest() == expected


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', type=Path)
    args = parser.parse_args()
    try:
        expected = checksum(args.image.name)
        if not verify(args.image, expected):
            parser.error('Image does not match ' + args.image.name)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print('OK', expected, args.image.name)
