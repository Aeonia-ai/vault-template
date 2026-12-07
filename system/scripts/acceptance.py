#!/usr/bin/env python3
"""Exercise the full local collection lifecycle with fictional files only.

Run from a Git checkout with --clone to test committed distribution contents.
Use --keep to retain the temporary workspace for independent agent recovery.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def operating_path(run, cli, root, workspace, created, capture, later_capture):
    """Drive approved operating functions through a collection's own CLI."""
    owner=json.loads(run(cli+['info',str(root)]))['owner_path']
    run(cli+['area',str(root),'media-and-influences','--path','studio/influences'])
    run(cli+['area',str(root),'kos-continuity','--path','continuity'])
    view=root/created
    draft=workspace/'draft.txt';packet=workspace/'proposal.json'
    sources=['--source',capture+'/source.md','--source',later_capture+'/source.md']
    def proposal(kind,text,extra=(),target=created,source_args=None):
        draft.write_text(text)
        selected_sources=sources if source_args is None else source_args
        value=json.loads(run(cli+['propose',str(root),target,*selected_sources,
                                 '--kind',kind,'--draft',str(draft),*extra]))
        packet.write_text(json.dumps(value))
        return value
    # A real edit between proposal and apply must be retained, not overwritten.
    proposal('summary','A proposed replacement summary.')
    human='\n## Author note\nRetain this separately authored text.\n'
    view.write_text(view.read_text()+human)
    failure=run(cli+['apply',str(root),str(packet),'--reviewed-by','acceptance-agent'],expect_failure=True)
    assert 'changed' in failure.lower() and human in view.read_text()
    proposal('summary','January12 second-hand delivery report; availability remains unverified.')
    run(cli+['apply',str(root),str(packet),'--reviewed-by','acceptance-agent'])
    first=Path(capture)/'source.md';later=Path(later_capture)/'source.md'
    import os
    first_link=os.path.relpath(root/first,view.parent).replace(os.sep,'/')
    later_link=os.path.relpath(root/later,view.parent).replace(os.sep,'/')
    understanding=('On January9 Robin offered a room-availability check if the outline was sent. '
                   'That condition did not record a separate promise to send it. '
                   'The January12 source records Rowan’s second-hand delivery report and no reply from Robin. '
                   'It does not establish an availability check; later current state is unknown.\n\n'
                   '[Earlier account]('+first_link+'). [Later account]('+later_link+').')
    proposal('section',understanding,('--section','Fictional current understanding'))
    run(cli+['apply',str(root),str(packet),'--reviewed-by','acceptance-agent'])
    assert human in view.read_text()
    index=view.parent/('+'+view.parent.name+'.index.md')
    route='- [Delayed greenhouse brief]('+view.name+') — Maintained attributed account and open question.'
    proposal('index',route,('--link',view.name),target=index.relative_to(root).as_posix(),source_args=['--source',created])
    run(cli+['apply',str(root),str(packet),'--reviewed-by','acceptance-agent'])
    routed=json.loads(run(cli+['retrieve',str(root),'delayed greenhouse brief']))
    hit=next(item for item in routed['items'] if item['path']==created)
    assert any(reason['field']=='index_gist' for reason in hit['why'])
    query_context=json.loads(run(cli+['context',str(root),'delayed greenhouse brief','--max-chars','12000']))
    assert any(item['path']==later_capture+'/original.txt' for item in query_context['items'])
    context=run(cli+['new',str(root),'practice','--title','Reflective reading','--area','kos-continuity']).strip()
    memory=run(cli+['new',str(root),'synthesis','--title','Attribution and remembered context','--area','kos-continuity']).strip()
    def rel(target,source):return os.path.relpath(root/target,(root/source).parent).replace(os.sep,'/')
    context_file=root/context
    context_file.write_text(context_file.read_text()+'\n## Reading scope\n\nFictional preference: make room for reflection and open questions without creating tasks.\n\n[Attributed account]('+rel(created,context)+'). [Memory association]('+rel(memory,context)+').\n')
    memory_file=root/memory
    memory_file.write_text(memory_file.read_text()+'\n## Tentative association\n\nHow does keeping speaker and event context change what it means to remember an account? This is an open question, not an empirical conclusion or accepted work.\n\n[Account]('+rel(created,memory)+'). [Reading context]('+rel(context,memory)+').\n')
    related=json.loads(run(cli+['related',str(root),memory]))
    assert any(item['path']==created for item in related['items'])
    bundle=json.loads(run(cli+['context',str(root),'--note',context,'--max-chars','16000']))
    assert any(item['path']==later_capture+'/original.txt' for item in bundle['items'])
    influence_input=workspace/'fictional-influence.txt'
    influence_input.write_text('Fictional scene: a lantern brightens when a listener repeats another speaker’s words. The scene makes no claim about real human memory.\n')
    influence_source=run(cli+['capture',str(root),str(influence_input),'--title','Fictional listening lantern scene'])
    interpretation=run(cli+['new',str(root),'synthesis','--title','Listening lantern interpretation','--area','media-and-influences','--source',influence_source+'/source.md'])
    adaptation=run(cli+['new',str(root),'intention','--title','Possible listening exercise','--area','media-and-influences','--source',interpretation])
    page=root/interpretation
    page.write_text(page.read_text()+'\n## Interpretation\nThe lantern suggests that remembering can be relational. This is an interpretation of fiction, not evidence about memory.\n')
    page=root/adaptation
    page.write_text(page.read_text()+'\n## Proposed adaptation\nPerhaps try a listening exercise that repeats a speaker’s phrasing. This is an unaccepted possibility, not an assigned task or proven intervention.\n')
    chain=json.loads(run(cli+['context',str(root),'--note',adaptation,'--limit','8','--max-chars','16000']))
    assert {interpretation,influence_source+'/original.txt'} <= {item['path'] for item in chain['items']}
    report=json.loads(run(cli+['review',str(root),'--source',later_capture+'/source.md']))
    assert later_capture+'/source.md' not in report['uncovered_sources']
    assert not report['stale_projections']
    # A later external author edit is visible as stale review evidence.
    before=view.read_bytes();view.write_bytes(before+b'\nExternal change for the review check.\n')
    assert json.loads(run(cli+['review',str(root)]))['stale_projections']
    view.write_bytes(before)
    return {'owner':owner,'record':created,'context':context,'memory':memory,
            'later_capture':later_capture,'routed_owner':hit['path'],
            'influence':{'source':influence_source,'interpretation':interpretation,'adaptation':adaptation}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--clone', action='store_true')
    parser.add_argument('--keep', action='store_true')
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1]
    workspace = Path(tempfile.mkdtemp(prefix='kb-acceptance-'))
    report = {'workspace': str(workspace), 'clone': args.clone, 'commands': []}

    def run(command,expect_failure=False):
        result = subprocess.run(command, capture_output=True, text=True)
        report['commands'].append({'command': command, 'exit': result.returncode,
                                   'stdout': result.stdout, 'stderr': result.stderr,'expected_failure':expect_failure})
        if expect_failure:
            if result.returncode==0:raise RuntimeError('expected command rejection: '+' '.join(command))
            return result.stderr.strip()
        if result.returncode:
            raise RuntimeError('command failed: ' + ' '.join(command))
        return result.stdout.strip()

    try:
        if args.clone:
            clone = workspace / 'clone'
            run(['git', 'clone', '--quiet', '--local', str(source.parent), str(clone)])
            source = clone / 'system'
        cli = [sys.executable, str(source / 'scripts/kb.py')]
        seed_cli=list(cli)
        root, restored = workspace / 'collection', workspace / 'restored'
        run(cli + ['init', str(root), '--owner', 'reader'])
        cli=[sys.executable,str(root/'system/scripts/kb.py')]
        run(cli + ['area', str(root), 'professional-relationships','--path','relationships'])
        intake = workspace / 'input.txt'
        intake.write_text('Fictional interaction, 2026-01-09. Robin will check room availability if the orchard outline is sent. No outline has been sent at this date. Later delivery is unknown.\n')
        capture = run(cli + ['capture', str(root), str(intake), '--title', 'Fictional orchard interaction'])
        created = run(cli + ['new', str(root), 'relationship', '--title', 'Orchard room inquiry',
                             '--area', 'professional-relationships', '--source', capture + '/source.md'])
        record = root / created
        record.write_text(record.read_text() + '\n## Fictional current understanding\n\nAs of January 9 Robin offered a conditional availability check. Sending the outline is the condition, not a separately recorded promise. Current delivery is unknown.\n')
        update = workspace / 'follow-up.txt'
        update.write_text('Fictional follow-up, 2026-01-12. Rowan reports that the orchard outline was sent. Robin has not yet replied. This is a second-hand report, not evidence of an availability check.\n')
        update_capture = run(cli + ['capture', str(root), str(update), '--title', 'Later orchard report'])
        operating=operating_path(run,cli,root,workspace,created,capture,update_capture)
        run(cli + ['check', str(root)])
        run(cli + ['backup', str(root), str(workspace / 'backup.zip')])
        run(cli + ['restore', str(workspace / 'backup.zip'), str(restored)])
        run([sys.executable, str(restored / 'system/scripts/kb.py'), 'check', str(restored)])
        hits = json.loads(run([sys.executable, str(restored / 'system/scripts/kb.py'), 'search', str(restored), 'orchard']))
        assert hits and (restored / capture / 'original.txt').read_bytes() == intake.read_bytes()
        distinct = json.loads(run([sys.executable, str(restored / 'system/scripts/kb.py'), 'search', str(restored), 'orchard', '--recent', '--sources', '--limit', '1']))
        assert distinct and distinct[0]['source_group'] == update_capture
        assert (restored / update_capture / 'original.txt').read_bytes() == update.read_bytes()
        restored_cli=[sys.executable,str(restored/'system/scripts/kb.py')]
        restored_context=json.loads(run(restored_cli+['context',str(restored),'--note',operating['context'],'--max-chars','16000']))
        assert any(item['path']==update_capture+'/original.txt' for item in restored_context['items'])
        assert not json.loads(run(restored_cli+['review',str(restored)]))['stale_projections']
        profile_results=[]
        for profile in ['team','project']:
            profile_root=workspace/profile
            run(seed_cli+['init',str(profile_root),'--profile',profile,'--owner','reader'])
            own=[sys.executable,str(profile_root/'system/scripts/kb.py')]
            run(own+['area',str(profile_root),'professional-relationships','--path','relationships'])
            cap=run(own+['capture',str(profile_root),str(intake),'--title','Fictional earlier account'])
            upd=run(own+['capture',str(profile_root),str(update),'--title','Fictional later account'])
            item=run(own+['new',str(profile_root),'relationship','--title','Orchard room inquiry','--area','professional-relationships','--source',cap+'/source.md'])
            path=profile_root/item;path.write_text(path.read_text()+'\n## Fictional current understanding\nEarlier view.\n')
            profile_results.append(operating_path(run,own,profile_root,workspace,item,cap,upd))
            run(own+['check',str(profile_root)])


        # An existing layout, custom instructions, raw note and attachment remain intact.
        legacy = workspace / 'legacy'
        (legacy / 'Notes').mkdir(parents=True)
        (legacy / 'AGENTS.md').write_text('Existing instructions retain authority.\n')
        (legacy / 'Notes/old.md').write_text('Original orchard observations with [[Existing convention]].\n')
        (legacy / 'attachment.bin').write_bytes(b'\x00\xffattachment\r\n')
        expected = {p.relative_to(legacy): p.read_bytes() for p in legacy.rglob('*') if p.is_file()}
        adopted = workspace / 'adopted'
        run(cli + ['adopt', str(legacy), str(adopted), '--owner', 'reader'])
        own_cli = [sys.executable, str(adopted / '.kb-template/scripts/kb.py')]
        run(own_cli+['area',str(adopted),'professional-relationships','--path','relationships'])
        cap=run(own_cli+['capture',str(adopted),str(intake),'--title','Earlier companion source'])
        upd=run(own_cli+['capture',str(adopted),str(update),'--title','Later companion source'])
        item=run(own_cli+['new',str(adopted),'relationship','--title','Orchard room inquiry','--area','professional-relationships','--source',cap+'/source.md'])
        path=adopted/item
        path.write_text(path.read_text()+'\n## Fictional current understanding\nEarlier view.\n')
        adopted_operating=operating_path(run,own_cli,adopted,workspace,item,cap,upd)
        adopted_restored=workspace/'adopted-restored'
        run(own_cli+['backup',str(adopted),str(workspace/'adopted.zip')])
        run(own_cli+['restore',str(workspace/'adopted.zip'),str(adopted_restored)])
        restored_own=[sys.executable,str(adopted_restored/'.kb-template/scripts/kb.py')]
        restored_bundle=json.loads(run(restored_own+['context',str(adopted_restored),'--note',adopted_operating['context'],'--max-chars','16000']))
        assert any(item['path']==upd+'/original.txt' for item in restored_bundle['items'])
        assert not json.loads(run(restored_own+['review',str(adopted_restored)]))['stale_projections']
        for original_path,data in expected.items():
            assert (adopted_restored/original_path).read_bytes()==data
        run(own_cli + ['check', str(adopted)])
        for path, data in expected.items():
            assert (legacy / path).read_bytes() == data == (adopted / path).read_bytes()
        report['result'] = 'PASS'
        report['restored_record'] = str(restored / created)
        report['restored_root']=str(restored)
        report['operating']=operating
        report['other_profiles']=profile_results
    except (OSError, ValueError, RuntimeError, AssertionError) as exc:
        report.update(result='FAIL', error=str(exc))
    (workspace / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    if report['result'] == 'PASS' and not args.keep:
        shutil.rmtree(workspace)
    return 0 if report['result'] == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
