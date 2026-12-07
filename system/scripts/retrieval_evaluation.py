#!/usr/bin/env python3
"""Compare actual index-guided retrieval with a no-navigation lexical control.

A small fictional benchmark: results are lookup evidence, not semantic or
currentness guarantees. The control uses the same ranker and collection but
hides navigation records, removing both index scoring and index hits.
"""
import json
from pathlib import Path
import tempfile

import kb
from knowledge import Collection
import retrieval

FIXTURES = {
    'notes/harbor.md': '# Harbor project\n\nA public art project. [Original](harbor-source.md) [Correction](harbor-correction.md)\n',
    'notes/harbor-source.md': '# Harbor account\n\n2024-01-01: Mira reported the harbor installation might open in June, weather permitting.\n',
    'notes/harbor-correction.md': '# Harbor correction\n\n2024-03-01: Mira corrected the opening estimate to September; it remains tentative.\n',
    'notes/harbor-person.md': '# Harbor person\n\nHarbor is also the nickname of a musician, not the installation.\n',
    'notes/quiet.md': '# Quiet work\n\nA reflective practice. [Source](quiet-source.md)\n',
    'notes/quiet-source.md': '# Quiet source\n\nAri described a pause as sometimes useful, not a cure or a requirement.\n',
    'notes/+topics.index.md': 'Waterfront opening: [Harbor project](harbor.md)\nGentle attention: [Quiet work](quiet.md)\n',
}
CASES = [
    {'id':'index-route', 'query':'waterfront opening', 'target':'notes/harbor.md', 'required':['notes/harbor-source.md','notes/harbor-correction.md'], 'qualifier':'tentative'},
    {'id':'temporal-correction', 'query':'harbor opening', 'target':'notes/harbor.md', 'required':['notes/harbor-source.md','notes/harbor-correction.md'], 'qualifier':'September'},
    {'id':'ambiguous-name', 'query':'harbor', 'target':'notes/harbor.md', 'required':['notes/harbor-person.md'], 'qualifier':'musician'},
    {'id':'qualified-claim', 'query':'gentle attention', 'target':'notes/quiet.md', 'required':['notes/quiet-source.md'], 'qualifier':'not a cure'},
    {'id':'unmatched-synonym', 'query':'mindful breathing', 'target':'notes/quiet.md', 'required':['notes/quiet-source.md'], 'qualifier':'not a cure'},
]

class WithoutNavigation:
    def __init__(self, store):
        self.store=store
        self.scope=store.scope
    def catalog(self):
        return {p:r for p,r in self.store.catalog().items() if r.role != 'navigation'}
    def relative(self, path):
        return self.store.relative(path)

def run():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)/'collection'
        kb.initialize(root,'personal','reader',announce=False)
        for name, body in FIXTURES.items():
            path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(body,encoding='utf-8')
        store=Collection(root,kb,scope='notes')
        modes={'lexical_control':WithoutNavigation(store),'index_guided':store}
        rows=[]
        for case in CASES:
            row={'case':case['id'],'query':case['query']}
            for label,mode in modes.items():
                hits=retrieval.retrieve(mode,case['query'],limit=5)['items']
                bundle=retrieval.context_bundle(mode,query=case['query'],limit=8,max_chars=12000)
                paths=[item['path'] for item in bundle['items']]
                row[label]={'hit_paths':[item['path'] for item in hits], 'target_at_5':case['target'] in [item['path'] for item in hits],
                            'required_paths_found':[p for p in case['required'] if p in paths],
                            'required_paths_total':len(case['required']), 'qualifier_in_excerpt':case['qualifier'] in bundle['markdown'],
                            'truncated':bundle['truncated']}
            rows.append(row)
        return {'fixture':'fictional fixed files v1','limit':5,'context_limit':8,'context_max_chars':12000,
                'control':'same lexical ranker with navigation records hidden; not a separate production mode',
                'limitations':['Small hand-authored corpus and queries; expected paths and qualifiers are fixture judgments.',
                               'Path and string recall do not establish answer correctness, source authority, identity resolution or currentness.',
                               'No embeddings or vector engine evaluated; no external host or real user tested.'], 'cases':rows}

if __name__=='__main__':
    print(json.dumps(run(),indent=2))
