"""Read-only lexical retrieval and explicit local-link navigation.

Scores are lookup clues, not claims of authority, accuracy or currentness.
"""
from pathlib import Path
import re


def _terms(value):
    if value is None:return set()
    return set(re.findall(r'[^\W_]+', str(value).casefold(), re.UNICODE))


def _item(record):
    return {'path':record.path, 'title':record.title, 'summary':record.summary,
            'kind':record.kind, 'role':record.role,
            'status':record.metadata.get('status', 'unknown'),
            'captured_at':record.captured_at, 'source_group':record.source_group,
            'warnings':list(record.warnings)}


def _route(source, link, direction):
    return {'direction':direction, 'source':source, 'target':link['target'],
            'relation':link.get('relation','link'), 'anchor':link.get('anchor',''),
            'line':link.get('line',0), 'description':link.get('description','')}


def retrieve(store, query, limit=8):
    catalog=store.catalog(); terms=_terms(query); scores={}; reasons={}
    if not terms or limit<=0:
        return {'query':query, 'scope':store.scope, 'items':[], 'ranking_note':'Lexical ranking is a lookup clue, not authority or truth.'}
    def add(path, score, reason):
        if score:
            scores[path]=scores.get(path,0)+score
            reasons.setdefault(path,[]).append(reason)
    for path,record in catalog.items():
        for label,value,weight in (('title',record.title,8),('summary',record.summary,5),
                                    ('index_gist',record.metadata.get('index_gist',''),6),
                                    ('path',path,4),('body',record.body,1)):
            matches=terms & _terms(value)
            if matches:add(path,len(matches)*weight,{'field':label,'terms':sorted(matches)})
        if record.role=='navigation':
            for link in record.links:
                matches=terms & _terms(link.get('description',''))
                if matches and link['target'] in catalog:
                    add(link['target'],len(matches)*6,{'field':'index_gist','via':path,
                        'line':link['line'],'description':link['description'],'terms':sorted(matches)})
    # A captured original, wrapper and manifest are one receipt. Prefer the
    # original where it exists; carry the matching route to it explicitly.
    groups={}
    for path,score in list(scores.items()):
        group=catalog[path].source_group
        if group:groups.setdefault(group,[]).append(path)
    for group,paths in groups.items():
        originals=[p for p,r in catalog.items() if r.source_group==group and r.role=='original_source']
        chosen=sorted(originals)[0] if originals else max(paths,key=lambda p:(scores[p],p))
        score=max(scores[p] for p in paths)
        combined=[]
        for p in paths:
            combined.extend(reasons[p])
            if p!=chosen:combined.append({'field':'capture_group','via':p,'group':group})
            scores.pop(p,None);reasons.pop(p,None)
        scores[chosen]=score;reasons[chosen]=combined
    ordered=sorted(scores,key=lambda p:(-scores[p],p))[:max(0,limit)]
    items=[]
    for path in ordered:
        item=_item(catalog[path]);item.update(score=scores[path],why=reasons[path]);items.append(item)
    return {'query':query,'scope':store.scope,'items':items,
            'ranking_note':'Lexical ranking is a lookup clue, not authority or truth.'}


def related(store, note, limit=8):
    path=store.relative(note);catalog=store.catalog();routes={}
    for source,record in catalog.items():
        for link in record.links:
            target=link['target']
            if source==path and target!=path and target in catalog:
                routes.setdefault(target,[]).append(_route(source,link,'outgoing'))
            if target==path and source!=path:
                routes.setdefault(source,[]).append(_route(source,link,'incoming'))
    items=[]
    for target in sorted(routes)[:max(0,limit)]:
        item=_item(catalog[target]);item['routes']=routes[target];items.append(item)
    return {'note':path,'scope':store.scope,'items':items,
            'relation_note':'Routes show explicit links or declared relations; they do not establish truth.'}


def context_bundle(store, query='', note=None, limit=8, max_chars=12000):
    catalog=store.catalog();selected=[];seen=set()
    limit=max(0,limit);selection_truncated=False
    def expand(seed, why):
        nonlocal selection_truncated
        # Follow outgoing routes depth-first so an owner's source and its
        # original are not displaced by unrelated incoming links or hits.
        pending=[(seed,why)]
        while pending and len(selected)<limit:
            item,reason=pending.pop();path=item['path']
            if path in seen:continue
            value=dict(item);value['inclusion']=reason;selected.append(value);seen.add(path)
            links=catalog[path].links
            for link in reversed(links):
                target=link['target']
                if target in catalog and target not in seen:
                    pending.append((_item(catalog[target]), {'route':_route(path,link,'outgoing')}))
        if any(item['path'] not in seen for item,_ in pending):selection_truncated=True
    if note is not None:
        path=store.relative(note);expand(_item(catalog[path]),'named note')
    if query and len(selected)<limit:
        hits=retrieve(store,query,limit=limit+1)['items']
        # Navigation is a route to an owner, so visit matched owners first.
        hits.sort(key=lambda item:item['role']=='navigation')
        for item in hits:
            if len(selected)>=limit:
                if item['path'] not in seen:selection_truncated=True
                continue
            reasons=item['why']
            # Bound repeated matching index rows, preferring a real route so
            # the retained reason still identifies where the hit came from.
            ordered=sorted(reasons,key=lambda reason:'via' not in reason)
            if len(ordered)>limit:selection_truncated=True
            expand(item,{'query_match':ordered[:limit]})
    # Paths and route coordinates are structural provenance and remain exact.
    # All other source text shares one budget across JSON fields and Markdown;
    # JSON escaping, field names, paths and per-route structure are overhead.
    max_chars=max(0,max_chars)
    remaining=max_chars
    truncated=selection_truncated
    headers=''.join('## '+item['path']+'\n' for item in selected)
    parts=[headers[:max_chars]]
    if len(headers)>max_chars:truncated=True
    # The excerpt appears twice (item and Markdown), so charge it twice.
    for index,item in enumerate(selected):
        text=catalog[item['path']].text
        prefix='\n### '+item['path']+'\n'
        room=max(0,max_chars-sum(map(len,parts))-len(prefix))
        share=remaining//(2*(len(selected)-index))
        excerpt=text[:min(share,room)]
        item['excerpt']=excerpt
        if excerpt:
            parts.append(prefix+excerpt);remaining-=2*len(excerpt)
        if len(excerpt)<len(text):truncated=True
        # Query selection reasons already appear in inclusion.
        item.pop('why',None)

    path_keys={'path','source','target','via','group','source_group','scope','note'}
    structural_keys={'field','direction'}
    def bound(value, key=''):
        nonlocal remaining,truncated
        if key=='excerpt':return value  # already charged above
        if isinstance(value,dict):return {k:bound(v,k) for k,v in value.items()}
        if isinstance(value,list):
            result=[]
            for entry in value:
                # Reason objects retain their path provenance even at zero budget.
                if not isinstance(entry,dict) and remaining<=0:
                    truncated=True;continue
                result.append(bound(entry,key))
            return result
        if isinstance(value,str) and key not in path_keys | structural_keys:
            clipped=value[:remaining];remaining-=len(clipped)
            if len(clipped)<len(value):truncated=True
            return clipped
        return value
    selected=bound(selected)
    query=bound(query,'query')
    return {'query':query,'note':store.relative(note) if note is not None else None,
            'scope':store.scope,'items':selected,'markdown':''.join(parts),
            'max_chars':max_chars,'truncated':truncated,
            'context_note':'Paths and excerpts are reading aids; check sources and their status.'}
