"""Helpers for notes written in session. Reads local source dumps; never calls a model or writes the database."""
import json
from pathlib import Path
from build import *

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
SOURCE=HERE.parent/'sources'/CH

def source(number):
    return json.loads((SOURCE/(number+'.json')).read_text(encoding='utf-8'))

def topic(number, blocks, entries, recap, intro=None):
    cfg=source(number)
    assert len(cfg['subtopics'])==1
    s=cfg['subtopics'][0]
    concepts={}
    for suffix,label,block,tip in entries:
        key=s['key'].rstrip('-')+'-'+suffix
        concepts[key]=con(block,label,tip)
        next(b for b in blocks if b['id']==block).setdefault('concepts',[]).append(key)
    return note(number,cfg['topic']['id'],cfg['topic']['name'],[sub(s['key'],s['id'],s['name'],blocks)],concepts,recap,intro=intro)

def maths_figure(fid,tool,params,caption):
    assert params.get('at')==0
    return F(fid,tool,params,caption)
