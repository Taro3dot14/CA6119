from pathlib import Path
from datetime import datetime, timezone
from time import perf_counter
import hashlib, os, sys, subprocess, json, shutil

work = Path.cwd()
audit = work.parent / 'audit'
task = (audit/'task.txt').read_bytes()
assert [item.name for item in work.iterdir()] == ['input.png']
env = {k:v for k,v in os.environ.items() if not k.startswith('CODEX_')}
args = [shutil.which('codex'),'--no-daemon','-a','never','exec','--ignore-user-config',
        '--ephemeral','--skip-git-repo-check','--json','--color','never',
        '-s','read-only','-m','gpt-6.3-astra','-c','model_reasoning_effort=high']
args += '--disable shell_tool --disable view_image --disable plugins --disable apps --disable browser_use --disable computer_use --disable image_generation --disable memories --disable multi_agent --disable shell_snapshot --disable unified_exec --enable skip_host_skill_discovery -c web_search=disabled -c project_doc_max_bytes=0'.split()
args += ['--image','input.png','-']
start = perf_counter()
record = dict(start=datetime.now(timezone.utc).isoformat(),argv=args[1:],
              initial_directory=[p.name for p in work.iterdir()],
              input_sha256=hashlib.sha256(Path('input.png').read_bytes()).hexdigest(),
              task_sha256=hashlib.sha256(task).hexdigest())
assert record['input_sha256']=='988cb5937a4af1640bb9c0a6a47d272e96b7a8bad624c3a3549a9a5910edd4a0'
with (audit/'events.jsonl').open('xb') as stdout, (audit/'stderr.log').open('xb') as stderr:
    proc = subprocess.run(args,input=task,env=env,stdout=stdout,stderr=stderr)
record.update(seconds=round(perf_counter()-start,3),exit_code=proc.returncode,
              finish=datetime.now(timezone.utc).isoformat())
(audit/'dispatch.json').write_text(json.dumps(record,indent=2))
print('Exit',proc.returncode, record['seconds'])
sys.exit(proc.returncode)
