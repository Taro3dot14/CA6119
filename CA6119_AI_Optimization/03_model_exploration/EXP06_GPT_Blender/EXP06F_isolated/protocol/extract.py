"""Validate the visible CLI event stream and extract the first script without rewriting it."""
from pathlib import Path
import json
import hashlib
import re
base = Path(__file__).resolve().parent
log = base/'audit'
events = [json.loads(line) for line in (log/'events.jsonl').read_text(encoding='utf8').splitlines()]
assert sum(e['type']=='turn.started' for e in events)==1
assert sum(e['type']=='turn.completed' for e in events)==1
items = [e['item'] for e in events if 'item' in e]
for item in items:
    if item['type']=='error' and item['message'].startswith('Under-development features enabled'):
        continue
    if item['type'] not in {'agent_message','reasoning'}:
        raise ValueError('Unapproved event '+item['type'])
answers = [e['item']['text'] for e in events if e['type']=='item.completed' and e['item']['type']=='agent_message']
assert len(answers)==1
answer = answers[0]
block = re.fullmatch(r'\s*```(?:python|py)?\s*\n(.*)\n```\s*',answer,re.DOTALL)
code = block[1] if block else answer
with (base/'execution'/'model.py').open('xb') as output:
    output.write(code.encode('utf8'))
print('script',len(code),'characters',hashlib.sha256(code.encode('utf8')).hexdigest())
print('removed surrounding code fence', bool(block))
