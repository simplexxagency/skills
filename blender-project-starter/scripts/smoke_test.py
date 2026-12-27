import argparse, base64, hashlib, json, struct, subprocess, sys, tempfile, zlib
from pathlib import Path
def png():
    def chunk(tag,payload):
        return struct.pack('>I',len(payload))+tag+payload+struct.pack('>I',zlib.crc32(tag+payload)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',8,8,8,2,0,0,0))+chunk(b'IDAT',zlib.compress((b'\x00'+b'\xF0\x80\x20'*8)*8))+chunk(b'IEND',b'')
def main():
    p=argparse.ArgumentParser();p.add_argument('--blender');a=p.parse_args()
    script=Path(__file__).with_name('prepare_project.py')
    data=png(); expected=hashlib.sha256(data).hexdigest()
    with tempfile.TemporaryDirectory(prefix='blender_starter_test_') as t:
        root=Path(t); orig=root/'original.png';orig.write_bytes(data)
        encoded=root/'transfer.b64'; encoded.write_bytes(base64.encodebytes(data))
        brief=root/'brief.md';brief.write_text('Test asset: match the test reference.',encoding='utf-8')
        common=[sys.executable,str(script),'--bytes',str(len(data)),'--brief',str(brief),'--base',str(root)]
        if a.blender: common+=['--blender',a.blender]
        direct=common+['--name','Direct test','--kind','prop','--reference',str(orig)]
        b64=common+['--name','Base64 test','--kind','character','--reference-b64',str(encoded),'--original-name','reference.png']
        failed=subprocess.run(direct+['--sha256','0'*64],capture_output=True,text=True)
        assert failed.returncode and not (root/'Direct test').exists()
        for args,name in [(direct,'Direct test'),(b64,'Base64 test')]:
            subprocess.run(args+['--sha256',expected],check=True)
            project=root/name; m=json.loads((project/'Reference/REFERENCE_MANIFEST.json').read_text())
            assert m['dimensions']==[8,8] and m['status']=='packed and sha256 verified' and m['sha256']==expected
            f=project/'Reference'/m['filename']
            assert hashlib.sha256(f.read_bytes()).hexdigest()==expected
            guard=project/'.codex/hooks/project_quality_guard.ps1'
            def check_guard():
                r=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-File',str(guard)],input='{"hook_event_name":"SessionStart"}',text=True,capture_output=True,check=True)
                return json.loads(r.stdout)['hookSpecificOutput']['additionalContext']
            assert 'PASS' in check_guard()
            hooks=project/'.codex/hooks'
            config=json.loads((project/'.codex/hooks.json').read_text())
            for event in ('SessionStart','UserPromptSubmit'):
                commands=[entry['command'] for group in config['hooks'][event] for entry in group['hooks']]
                assert len(commands)==2 and any('render_budget_guard.ps1' in c for c in commands)
            assert (hooks/'RENDER_BUDGET.md').is_file()
            render=['powershell.exe','-NoProfile','-NonInteractive','-File',str(hooks/'render_budget_guard.ps1')]
            context=subprocess.run(render,input='{"hook_event_name":"SessionStart"}',text=True,capture_output=True,check=True)
            assert 'no video or frame-sequence' in json.loads(context.stdout)['hookSpecificOutput']['additionalContext'].lower()
            for artifact,extra,expected_code in [('model',[],0),('video',[],2),('qa-still',['-ViewportInsufficient','-Reason','Inspect a seam'],0),('qa-still',['-ViewportInsufficient','-Reason','Inspect a seam','-Count','2'],2),('video',['-ExplicitlyRequested'],0)]:
                result=subprocess.run(render+['-Mode','Check','-Artifact',artifact]+extra,capture_output=True,text=True)
                assert result.returncode==expected_code, result.stdout+result.stderr
            assert 'No unsolicited photos' in (project/'ASTRA_PROMPT.md').read_text()
            f.write_bytes(b'bad'); assert 'FAILED' in check_guard();f.write_bytes(data)
            blend=project/m['blend']; before=hashlib.sha256(blend.read_bytes()).hexdigest()
            failed=subprocess.run(args+['--sha256',expected],capture_output=True,text=True)
            assert failed.returncode and hashlib.sha256(blend.read_bytes()).hexdigest()==before
        print('PASS: direct and base64, packed reference, guard positive/negative, wrong hash and overwrite refusal.')
    print('Temporary tests cleaned.')
if __name__=='__main__':main()
