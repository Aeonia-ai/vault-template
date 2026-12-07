#!/usr/bin/env python3
"""Create or reconcile a human-editable record of the 33 family decisions."""
import argparse
import json
from pathlib import Path
import sys
import kb


def reconcile(root, existing=None):
    root=Path(root).resolve(); cfg=kb.load_config(root)
    recipes=kb.subjects(root); selected=cfg.get('selected_areas',{})
    if existing is not None:
        if not isinstance(existing,dict) or existing.get('version') != 1 or not isinstance(existing.get('families'),list):
            raise ValueError('not a subject coverage manifest; refusing to overwrite')
        slugs=[row.get('slug') for row in existing['families'] if isinstance(row,dict)]
        if len(slugs) != len(existing['families']) or len(slugs) != len(set(slugs)):
            raise ValueError('invalid or duplicate family rows')
    previous={row['slug']:row for row in (existing or {}).get('families',[])}
    known={r['slug'] for r in recipes}
    if set(previous)-known:
        raise ValueError('manifest contains unknown families; reconcile before proceeding')
    rows=[]
    for recipe in recipes:
        slug=recipe['slug']; prior=previous.get(slug,{})
        if slug in selected:
            if prior.get('status') == 'owned elsewhere':
                raise ValueError('family is both selected and owned elsewhere; reconcile: '+slug)
            rows.append({'slug':slug,'status':'selected','route':selected[slug],
                         'reason':prior.get('reason','Selected in kb.json')})
        elif prior.get('status')=='owned elsewhere':
            if not prior.get('route','').strip() or not prior.get('reason','').strip():
                raise ValueError('external family needs an owner route and reason: '+slug)
            rows.append({'slug':slug,'status':'owned elsewhere','route':prior['route'],'reason':prior['reason']})
        else:
            if prior.get('status') == 'selected':
                raise ValueError('previously selected family no longer in kb.json; reconcile: '+slug)
            if prior and prior.get('status') != 'available when needed':
                raise ValueError('unknown family status: '+slug)
            rows.append({'slug':slug,'status':'available when needed',
                         'route':f"{cfg.get('kit_path','system')}/methods/subject-workflows.md",
                         'reason':prior.get('reason','Recipe available; no subject selected')})
    return {'version':1,'families':rows}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root');parser.add_argument('manifest',help='collection-relative JSON path')
    parser.add_argument('--refresh',action='store_true',help='reconcile an existing manifest')
    args=parser.parse_args();root=Path(args.root).resolve();path=kb.contained(root,args.manifest)
    owner=kb.contained(root,kb.load_config(root)['owner_path'])
    if not kb.is_within(path,owner):raise ValueError('manifest must be inside the selected owner')
    if path.exists() and not args.refresh:raise ValueError('manifest exists; use --refresh after inspecting it')
    existing=json.loads(path.read_text(encoding='utf-8')) if path.exists() else None
    result=reconcile(root,existing)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(path.relative_to(root))

if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError,json.JSONDecodeError) as exc:
        print(str(exc),file=sys.stderr);sys.exit(1)
