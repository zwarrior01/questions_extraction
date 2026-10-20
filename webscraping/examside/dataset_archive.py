#!/usr/bin/env python3
"""Publish/restore the single CSV as checksum-verified, GitHub-sized XZ parts.

Python standard library only. No Git LFS, accounts, keys or paid storage.
"""
import argparse
import hashlib
import json
import lzma
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CHUNK = 8 * 1024 * 1024
PART_BYTES = 90 * 1024 * 1024


def pack(csv, manifest):
    manifest.parent.mkdir(parents=True, exist_ok=True)
    compressor = lzma.LZMACompressor(preset=1)
    digest = hashlib.sha256(); size = 0; parts = []; output = None
    part_size = 0; part_hash = None

    def emit(data):
        nonlocal output, part_size, part_hash
        while data:
            if output is None:
                name = csv.name + '.xz.part' + str(len(parts) + 1).zfill(3)
                output = (manifest.parent / name).open('wb')
                parts.append({'file': name}); part_size = 0; part_hash = hashlib.sha256()
            block, data = data[:PART_BYTES-part_size], data[PART_BYTES-part_size:]
            output.write(block); part_hash.update(block); part_size += len(block)
            if part_size == PART_BYTES:
                output.close(); output = None
                parts[-1].update(bytes=part_size, sha256=part_hash.hexdigest())

    try:
        with csv.open('rb') as source:
            while block := source.read(CHUNK):
                digest.update(block); size += len(block); emit(compressor.compress(block))
        emit(compressor.flush())
    finally:
        if output is not None:
            output.close()
            parts[-1].update(bytes=part_size, sha256=part_hash.hexdigest())
    result = {'format': 'xz-parts-v1', 'csv': csv.name, 'bytes': size,
              'sha256': digest.hexdigest(), 'parts': parts}
    temporary = manifest.with_suffix('.tmp')
    temporary.write_text(json.dumps(result, indent=2) + '\n')
    temporary.replace(manifest)
    return result


def restore(manifest, output, verify=False):
    spec = json.loads(manifest.read_text())
    if spec.get('format') != 'xz-parts-v1' or not spec.get('parts'):
        raise ValueError('Unrecognized archive manifest')
    work = ROOT / 'work/examside/restore'; work.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work) as folder:
        folder = Path(folder); joined = folder / 'archive.xz'
        with joined.open('wb') as archive:
            for part in spec['parts']:
                name = part['file']
                if Path(name).name != name:
                    raise ValueError('Invalid archive part filename')
                digest = hashlib.sha256(); size = 0
                with (manifest.parent / name).open('rb') as source:
                    while block := source.read(CHUNK):
                        digest.update(block); size += len(block); archive.write(block)
                if size != part['bytes'] or digest.hexdigest() != part['sha256']:
                    raise ValueError('Archive part checksum mismatch: ' + name)
        digest = hashlib.sha256(); size = 0; temporary = folder / 'questions.csv'
        with lzma.open(joined, 'rb') as source, temporary.open('wb') as target:
            while block := source.read(CHUNK):
                digest.update(block); size += len(block)
                if not verify:
                    target.write(block)
        if size != spec['bytes'] or digest.hexdigest() != spec['sha256']:
            raise ValueError('Restored CSV checksum mismatch; existing output preserved')
        if not verify:
            output.parent.mkdir(parents=True, exist_ok=True)
            temporary.replace(output)
    return {'verified_bytes': size, 'sha256': digest.hexdigest(), 'restored': not verify}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['pack', 'restore', 'verify'])
    parser.add_argument('--csv', type=Path, default=ROOT / 'data/examside_questions.csv')
    parser.add_argument('--manifest', type=Path, default=ROOT / 'data/examside_questions.archive.json')
    args = parser.parse_args()
    result = pack(args.csv, args.manifest) if args.command == 'pack' else restore(args.manifest, args.csv, args.command == 'verify')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
