"""Validate the completed manual NCERT chapters without APIs or database writes."""
import collections
import hashlib
import json
import pathlib
import re

ROOT=pathlib.Path(__file__).resolve().parents[1]
SOURCE=ROOT/'experiments/manual_chunks'

def main():
    result=[]
    for ch,n_pages,n_chunks,n_examples,n_exercises in [(8,13,52,5,16),(9,22,68,10,20),(10,24,71,8,20)]:
        folder=SOURCE/f'ch{ch:02}';index=json.loads((folder/'chunks.json').read_text())
        chunks=sorted([c for f in (folder/'chunks').glob('*.json') for c in json.loads(f.read_text())['chunks']],key=lambda c:c['chunk_index'])
        tax=json.loads((folder/'taxonomy.json').read_text())
        subs={s['id']:t['topic_id'] for t in tax['topics'] for s in t['subtopics']}
        images=json.loads((folder/'uploaded_images.json').read_text())['figures']
        im_by_label={f['label']:f for f in images};assert len(im_by_label)==len(images)
        assert len(list((folder/'pages').glob('*.md')))==n_pages
        assert len(chunks)==n_chunks and [c['chunk_index'] for c in chunks]==list(range(n_chunks))
        assert index['manual_chunks_count']==n_chunks
        assert len({c['chunk_text'] for c in chunks})==n_chunks
        numbered=[];links=0
        for c in chunks:
            assert 0<len(c['chunk_text'])<=2500
            assert '[UNREADABLE]' not in c['chunk_text']
            assert 1<=c['page_start']<=c['page_end']<=n_pages
            assert c['chapter_id']==index['chapter_id']
            assert c['topic_id'] is None or subs[c['subtopic_id']]==c['topic_id']
            expected={f'Source plate p{n:03}' for n in range(c['page_start'],c['page_end']+1)}
            assert expected=={f for f in c['figures'] if f.startswith('Source plate ')}
            assert set(c['figures'])<=set(im_by_label)
            links+=len(c['figures'])
            for formula in c['formulas'] or []:
                assert formula['latex'].count('{')==formula['latex'].count('}'),(ch,c['chunk_index'])
                assert r'\tag{' not in formula['latex']
                if formula['number']:numbered.append(formula['number'])
            # A copied derivation line must not be accidentally inserted twice.
            lines=[x.strip() for x in c['chunk_text'].splitlines()]
            assert not any(a==b and a.startswith('=') for a,b in zip(lines,lines[1:])),(ch,c['chunk_index'])
        assert len(numbered)=={8:16,9:29,10:23}[ch]
        items=json.loads((folder/'items.json').read_text())
        assert len(items['examples'])==n_examples and len(items['exercises'])==n_exercises
        assert sum('**Example ' in c['chunk_text'] and '**Answer**' in c['chunk_text'] for c in chunks)==n_examples
        for kind in ['examples','exercises']:
            for item in items[kind]:
                assert item['subtopic_ids'] and all(s in subs for s in item['subtopic_ids']),(ch,item['label'])
        for image in images:
            assert image['chapter_id']==index['chapter_id']
            assert image['image_url'].startswith('https://xuzzwexknlfkifsjkyyy.supabase.co/storage/v1/object/public/textbook-figures/')
            assert re.fullmatch('[0-9a-f]{64}',image['sha256'])
        result.append(dict(chapter=ch,pages=n_pages,chunks=n_chunks,examples=n_examples,exercises=n_exercises,figure_crops=sum(f['asset_kind']=='figure' for f in images),source_pages=sum(f['asset_kind']=='source_page' for f in images),longest_chunk=max(len(c['chunk_text']) for c in chunks),image_links=links,numbered_equation_occurrences=len(numbered),status='pass'))
    print(json.dumps(result,ensure_ascii=False,indent=2))
    (SOURCE/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':main()
