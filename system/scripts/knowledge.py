"""Scoped, read-only records shared by retrieval and reviewed maintenance.

The caller supplies the existing kb module as api so path/config/candidate
rules have one owner. Metadata supports scalars, JSON values and scalar blocks;
unsupported YAML remains in the source with a visible warning.
"""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

TEXT_SUFFIXES={'.md','.txt','.csv','.json','.yaml','.yml','.py','.js','.ts','.rst','.html'}


def parse_metadata(text):
    if not text.startswith('---\n'):
        return {},text,[]
    end=re.search(r'^---\s*$',text[4:],re.M)
    if not end:
        return {},text,['Unclosed frontmatter; full source retained.']
    stop=4+end.start(); body=text[4+end.end():].lstrip('\n')
    lines=text[4:stop].splitlines();meta={};warnings=[];i=0
    while i<len(lines):
        line=lines[i];i+=1
        if not line.strip() or line.lstrip().startswith('#'):continue
        match=re.match(r'^([A-Za-z_][\w-]*):\s*(.*)$',line)
        if not match:
            warnings.append('Unsupported metadata line retained: '+line.strip());continue
        key,value=match.groups()
        if value in ('>','>-','>+','|','|-','|+'):
            block=[]
            while i<len(lines) and (not lines[i].strip() or lines[i][:1].isspace()):
                block.append(lines[i].strip());i+=1
            meta[key]=(' '.join(block) if value.startswith('>') else '\n'.join(block)).strip();continue
        if not value:
            meta[key]='';warnings.append('Structured or empty metadata not parsed: '+key);continue
        try:meta[key]=json.loads(value)
        except (ValueError,TypeError):
            if value.startswith("'") and value.endswith("'"):meta[key]=value[1:-1].replace("''", "'")
            else:
                meta[key]=value
                if value.startswith(('[','{','&','*','!','"','? ','|','>')):
                    warnings.append('Unsupported inline YAML retained without interpretation: '+key)
    return meta,body,warnings


def fence_state(line, state):
    """Track CommonMark fenced blocks; shorter or different markers stay content."""
    match=re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$',line)
    if not match:return state,False
    marker,tail=match.groups()
    if state is None:
        if marker[0]=='`' and '`' in tail:return state,False
        return (marker[0],len(marker)),True
    if marker[0]==state[0] and len(marker)>=state[1] and not tail.strip():
        return None,True
    return state,False


def anchors(text):
    """Return basic ATX heading anchors, including duplicate-heading suffixes."""
    found=set();counts={};fence=None
    for line in text.splitlines():
        fence,delimiter=fence_state(line,fence)
        if delimiter or fence:continue
        match=re.match(r'^#{1,6}\s+(.+?)\s*#*\s*$',line)
        if match:
            key=re.sub(r'\s+','-',re.sub(r'[^\w\s-]','',match.group(1).lower()).strip())
            number=counts.get(key,0);counts[key]=number+1
            found.add(key+('-'+str(number) if number else ''))
    return found


@dataclass(frozen=True)
class Record:
    path:str
    text:str
    body:str
    metadata:dict
    sha256:str
    role:str
    links:tuple
    warnings:tuple
    captured_at:str=''
    source_group:str=''
    @property
    def title(self):return str(self.metadata.get('title') or Path(self.path).stem)
    @property
    def summary(self):return str(self.metadata.get('summary') or '')
    @property
    def kind(self):return str(self.metadata.get('type') or 'record')


class Collection:
    """A selected collection/owner view, not a second storage authority."""
    def __init__(self,root,api,scope=None):
        self.root=Path(root).resolve();self.api=api;self.cfg=api.load_config(self.root)
        self._kit=api.contained(self.root,self.cfg.get('kit_path','.'))
        self._capture_root=api.contained(self.root,self.cfg.get('capture_path','captures'))
        self._owner=api.contained(self.root,self.cfg['owner_path'])
        self._legacy=api.legacy_index(self.root,self.cfg)
        paths=api.candidate_files(self.root,all_owner_files=True)
        self._paths={p.relative_to(self.root).as_posix():p for p in paths if self._permitted(p)}
        self.scope=''
        if scope not in (None,'','.'):
            p=api.contained(self.root,scope)
            if not p.exists():raise ValueError('scope does not exist: '+str(scope))
            p=api.anchor_within(p,self.root);self.scope=p.relative_to(self.root).as_posix()
            capture=self._capture_root
            if p.is_file() and p.parent.parent.resolve()==capture.resolve():
                self.scope=p.parent.relative_to(self.root).as_posix()
            if not any(self._in_scope(rel) for rel in self._paths):
                raise ValueError('scope has no selected-owner records: '+str(scope))
        self._catalog=None;self._capture_cache={}

    def _permitted(self,path):
        """Recheck exclusions after canonicalization; aliases cannot widen ownership."""
        path=self.api.anchor_within(path,self.root)
        capture=self._capture_root
        if capture.exists() and self.api.is_within(path,capture):return True
        if self.api.is_within(path,self._kit):return False
        if self.api.preserved_file(self.root,path,self._legacy):return True
        relative=path.relative_to(self.root)
        if any(part.startswith('.') for part in relative.parts):return False
        owner=self._owner
        if not self.api.is_within(path,owner):return False
        if owner.resolve()==self.root.resolve():
            if relative.parts[0] in self.api.NAMESPACES:return False
            if relative.as_posix() in ('README.md','BOOTSTRAP.md','AGENTS.md','CLAUDE.md','kb.json'):return False
        return True

    def _in_scope(self,relative):
        return not self.scope or relative==self.scope or relative.startswith(self.scope+'/')

    def relative(self,relative):
        p=self.api.contained(self.root,relative)
        if not p.is_file():raise ValueError('record does not exist: '+str(relative))
        p=self.api.anchor_within(p,self.root)
        rel=p.relative_to(self.root).as_posix()
        if rel not in self._paths or not self._in_scope(rel) or not self._permitted(p):
            raise ValueError('record is outside selected scope: '+rel)
        return rel

    def path(self,relative):
        return self._paths[self.relative(relative)]

    def fingerprint(self,relative):
        digest=hashlib.sha256()
        with self.path(relative).open('rb') as f:
            for chunk in iter(lambda:f.read(1024*1024),b''):digest.update(chunk)
        return digest.hexdigest()

    def resolve(self,source,raw,wiki=False,diagnostics=False):
        """Resolve a supported local link inside the same selected reading scope."""
        parsed=urlsplit(str(raw))
        if parsed.scheme or parsed.netloc:return {'target':None,'reason':'external'} if diagnostics else None
        original=unquote(parsed.path);anchor=unquote(parsed.fragment)
        source=self.relative(source)
        if not original:candidates=[source]
        elif wiki or original.startswith('/'):
            name=original.lstrip('/')
            if wiki and not Path(name).suffix:name+='.md'
            candidates=[name]
            if wiki:candidates.append((Path(source).parent/name).as_posix())
        else:candidates=[(Path(source).parent/original).as_posix()]
        reasons=set()
        for name in candidates:
            try:p=self.api.contained(self.root,name)
            except (ValueError,OSError):reasons.add('external');continue
            if not p.exists():reasons.add('missing');continue
            try:rel=self.relative(name)
            except (ValueError,OSError):reasons.add('scope');continue
            return {'target':rel,'anchor':anchor}
        reason='scope' if 'scope' in reasons else ('missing' if 'missing' in reasons else 'external')
        return {'target':None,'reason':reason} if diagnostics else None

    def _capture(self,path):
        capture=self._capture_root
        if path.parent.parent.resolve()==capture.resolve():
            manifest=path.parent/'source.json'
            if manifest.is_symlink():raise ValueError('capture manifest must not be an alias')
            if manifest.exists():self.path(manifest.relative_to(self.root))
        return self.api.capture_details(self.root,path,self.cfg,self._capture_cache) or {}

    def dependencies(self,relative):
        """Bind a captured reference to its original bytes and immediate metadata."""
        path=self.path(relative);names={self.relative(relative)}
        details=self._capture(path)
        if details:
            for child in path.parent.iterdir():
                rel=child.relative_to(self.root).as_posix()
                if child.is_symlink():raise ValueError('capture dependency must not be an alias: '+rel)
                if child.is_file() and rel in self._paths and self._in_scope(rel):names.add(rel)
        return {name:self.fingerprint(name) for name in sorted(names)}

    def catalog(self):
        if self._catalog is not None:return self._catalog
        result={}
        for rel,path in sorted(self._paths.items()):
            if not self._in_scope(rel):continue
            current=self.relative(rel)
            if current!=rel:raise ValueError('record path changed since selection: '+rel)
            path=self.path(rel)
            details=self._capture(path)
            role='record';warnings=[];text='';body='';meta={};digest=None
            if path.suffix.lower() in TEXT_SUFFIXES:
                data=path.read_bytes();digest=hashlib.sha256(data).hexdigest()
                if b'\0' not in data[:4096]:
                    text=data.decode('utf-8',errors='replace');meta,body,warnings=parse_metadata(text)
                    try:data.decode('utf-8')
                    except UnicodeDecodeError:warnings.append('Non-UTF-8 text rendered with replacements; original bytes retained.')
                else:warnings.append('Binary content retained; no text extraction.')
            else:warnings.append('Asset retained; no text extraction for this file type.')
            if path.name.startswith('+') and path.name.endswith('.index.md'):role='navigation'
            elif details and path.name==details.get('original'):
                role='original_source';body=text;meta={'type':'source'}
                try:
                    manifest=self.path(path.parent.relative_to(self.root)/'source.json')
                    values=json.loads(manifest.read_text())
                    meta['title']=values.get('title') or values.get('original_name') or path.name
                except (OSError,ValueError,TypeError,KeyError):pass
            elif details and path.name=='source.json':role='capture_manifest'
            elif details and path.name=='source.md':role='source_record'
            elif path.name=='overview.md':role='overview'
            elif meta.get('type')=='thread':role='thread'
            elif meta.get('type')=='session':role='session'
            if not text and warnings:role='asset'
            links=[];fence=None
            offset=len(text.splitlines())-len(body.splitlines())
            for n,line in enumerate(body.splitlines(),offset+1):
                fence,delimiter=fence_state(line,fence)
                if delimiter or fence:continue
                for raw,wiki in self.api.link_targets(line):
                    destination=self.resolve(rel,raw,wiki,diagnostics=True)
                    if destination and destination.get('target'):
                        links.append(dict(destination,raw=raw,line=n,description=line.strip(),relation='link'))
                    elif not urlsplit(raw).scheme:
                        warnings.append(('Unresolved link: ' if destination.get('reason')=='missing' else 'Outside selected reading scope: ')+raw)
            relations=meta.get('relations',[])
            if isinstance(relations,list):
                for relation in relations:
                    if not isinstance(relation,dict) or not isinstance(relation.get('target'),str):
                        warnings.append('Unsupported declared relation retained.');continue
                    # Explicit relation paths are collection-root-relative, like wiki links.
                    target=self.resolve(rel,relation['target'],True,diagnostics=True)
                    if target and target.get('target'):links.append(dict(target,raw=relation['target'],line=0,description='Declared relation',relation=str(relation.get('type') or 'link')))
                    else:warnings.append(('Unresolved declared relation: ' if target.get('reason')=='missing' else 'Outside selected reading scope: ')+relation['target'])
            elif relations:warnings.append('relations requires a JSON array; raw metadata retained.')
            result[rel]=Record(rel,text,body,meta,digest or self.fingerprint(rel),role,tuple(links),tuple(warnings),details.get('captured_at',''),details.get('source_group',''))
        self._catalog=result;return result

    def managed(self,relative):
        """Return an editable derived Markdown owner, never a preserved source/control file."""
        path=self.path(relative);rel=self.relative(relative)
        if path.suffix.lower()!='.md':raise ValueError('maintenance requires a Markdown record')
        if self.api.preserved_file(self.root,path,self._legacy):
            raise ValueError('preserved original cannot be maintained: '+rel)
        capture=self._capture_root
        if capture.exists() and self.api.is_within(path,capture):raise ValueError('captured sources cannot be maintained: '+rel)
        owner=self._owner
        if not self.api.is_within(path,owner):raise ValueError('target is outside selected owner')
        note=self.catalog().get(rel)
        if note is None:raise ValueError('target is outside selected scope')
        if note.role=='navigation':return path
        if note.metadata.get('owner')!=self.cfg['owner'] or note.kind=='source':
            raise ValueError('target is not derived knowledge for this owner: '+rel)
        for field in ('title','type','owner','status','summary'):
            if field not in note.metadata:raise ValueError('target lacks metadata: '+field)
        return path

    def state_dir(self):
        """Locate durable maintenance receipts inside the existing toolkit boundary."""
        relative=(self._kit/'state/knowledge').relative_to(self.root)
        current=self.root
        for part in relative.parts:
            current=current/part
            if current.is_symlink():raise ValueError('maintenance state must not use symlink paths')
        return self.api.contained(self.root,relative)
