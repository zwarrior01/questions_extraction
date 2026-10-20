"""Read immutable source snapshots retained when merging earlier checkpoints."""
import gzip
import hashlib
import json


def snapshots(state):
    manifest = state / 'source-snapshots' / 'manifest.json'
    if not manifest.exists():
        return
    for entry in json.loads(manifest.read_text())['responses']:
        path = state / 'source-snapshots' / entry['file']
        # Filenames are content hashes, never arbitrary paths from a manifest.
        assert path.name == entry['file'] == entry['sha256'] + '.html.gz'
        body = gzip.decompress(path.read_bytes())
        if hashlib.sha256(body).hexdigest() != entry['sha256']:
            raise ValueError('Source snapshot hash mismatch: ' + str(path))
        yield entry['url'], body, entry.get('context', {})
