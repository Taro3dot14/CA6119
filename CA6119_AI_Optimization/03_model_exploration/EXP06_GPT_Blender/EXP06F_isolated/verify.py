"""Read-only cross-check of archived CLI, execution and mesh evidence."""
from pathlib import Path
from hashlib import sha256
import json

base = Path(__file__).resolve().parent

def read(relative):
    return json.loads((base/relative).read_text(encoding='utf8'))

def digest(relative):
    return sha256((base/relative).read_bytes()).hexdigest()

run = read('protocol/dispatch.json')
seal = read('raw_export/seal.json')
args = run['argv']
assert args.count('--image') == 1 and args[args.index('--image')+1] == 'input.png'
assert run['initial_directory'] == ['input.png'] and run['exit_code'] == 0
assert '--ephemeral' in args and 'resume' not in args
assert digest('protocol/task.txt') == run['task_sha256']
assert digest('input/input.png') == seal['input_sha256'] == run['input_sha256']
events = [json.loads(line) for line in (base/'protocol/events.jsonl').read_text(encoding='utf8').splitlines()]
assert [e['type'] for e in events] == ['thread.started','item.completed','turn.started','item.completed','turn.completed']
assert events[1]['item']['message'].startswith('Under-development features enabled')
reply = events[3]['item']
assert reply['type'] == 'agent_message'
assert sha256(reply['text'].encode('utf8')).hexdigest() == digest('model.py') == seal['script_sha256']
assert digest('generate.py') == seal['runner_sha256']
probe = read('protocol/probe_result.json')
assert probe['token_is_appcontainer'] == seal['token_is_appcontainer'] == 1
assert seal['outside_read']=='permission denied'
assert all(v=='permission denied' for k,v in probe.items() if k.endswith(('.py','.md','.txt')))
for name in ('probe_process','generator_process'):
    job = read('protocol/'+name+'.json')
    assert job['exit_code']==0 and job['capabilities']==[]
assert not seal['linked_images']
for filename,expected in seal['raw_sha256'].items():
    assert digest('raw_export/'+filename) == expected
m = read('notes/metrics.json')
for native,check in [('raw','original_reimport'),('scaled','scaled_reimport')]:
    assert m[check]['triangle_delta']==0 and m[check]['max_abs_bound_error']<1e-6
    assert m[native]['object_count']==m[check]['object_count']
    assert m[native]['triangles']==m[check]['triangles']
assert abs(m['size_mm'][2]-200)<.002
print('Verified one image, one turn, first response, AppContainer records, sealed files and OBJ metrics.')

