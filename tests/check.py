#!/usr/bin/env python3
"""Check the kit: skill headers, links, and that the code in the skills runs. Needs Node.js 22.18+ and curl. No key, no credits."""
import base64
import hashlib
import hmac
import json
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failed = []


def check(name, ok, detail=''):
    print(('ok    ' if ok else 'FAIL  ') + name + ('' if ok else f'\n      {detail}'))
    if not ok:
        failed.append(name)


def node(code):
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / 'test.ts'
        file.write_text(code)
        result = subprocess.run(['node', str(file)], capture_output=True, text=True, timeout=30)
    return result.returncode == 0, result.stderr[-600:]


code = {}
for file in sorted((ROOT / 'skills').glob('*/SKILL.md')):
    text = file.read_text()
    header = re.match(r'---\n(.*?)\n---\n', text, re.S)
    fields = dict(line.split(': ', 1) for line in header[1].splitlines()) if header else {}
    name = file.parent.name
    check(f'{name}: header', fields.get('name') == name and 50 < len(fields.get('description', '')) <= 1024, fields)
    check(f'{name}: under 500 lines', text.count('\n') < 500)
    for block in re.findall(r'```json\n(.*?)```', text, re.S):
        json.loads(block)
    code[name] = '\n'.join(re.findall(r'```typescript\n(.*?)```', text, re.S))

API = '''
import assert from "node:assert/strict";
process.env.LEADBOXER_API_KEY = "test-key";
let status = 200, body: unknown = {}, calls: any[] = [];
globalThis.fetch = (async (url: string, init: any) => { calls.push([url, init.headers["x-api-key"]]); return Response.json(body, { status }); }) as any;
'''
check('ip-lookup code', *node(API + code['leadboxer-ip-lookup'] + '''
body = { ipOrganization: "Example", ipDomain: "example.com" };
assert.deepEqual(await companyByIp("2001:db8::1"), { name: "Example", domain: "example.com" });
assert.deepEqual(calls[0], ["https://api.leadboxer.com/v1/ip-lookup?ip=2001%3Adb8%3A%3A1", "test-key"]);
body = { ipIsp: "Provider" }; assert.equal(await companyByIp("192.0.2.1"), null);
status = 401; await assert.rejects(companyByIp("192.0.2.1"), /401/);
'''))
check('enrich-signup code', *node(API + code['leadboxer-enrich-signup'] + '''
body = { organizationName: "Example", organizationAddress: { organizationCountry: "Netherlands" } };
assert.equal((await companyByEmail("Jane@Example.com"))?.country, "Netherlands");
assert.equal(calls[0][0], "https://api.leadboxer.com/v1/domain-lookup?domain=example.com");
assert.equal(await companyByEmail("jane@gmail.com"), null); assert.equal(calls.length, 1);
status = 404; assert.equal(await companyByEmail("jane@unknown.example"), null);
'''))
now, sent = str(int(time.time())), '{"type":"lead"}'
signature = base64.b64encode(hmac.new(b'a-secret', f'msg_1.{now}.{sent}'.encode(), hashlib.sha256).digest()).decode()
check('webhooks code', *node(code['leadboxer-webhooks'] + f'''
import assert from "node:assert/strict";
const secret = "whsec_{base64.b64encode(b'a-secret').decode()}", body = {sent!r};
const headers = {{ "webhook-id": "msg_1", "webhook-timestamp": "{now}", "webhook-signature": "v1,AAAA v1,{signature}" }};
assert.equal(isValid(secret, headers, body), true);
assert.equal(isValid(secret, headers, body + " "), false);
assert.equal(isValid(secret, {{ ...headers, "webhook-timestamp": "soon" }}, body), false);
assert.equal(isValid(secret, {{ ...headers, "webhook-signature": "v1" }}, body), false);
assert.equal(isValid(secret, {{}}, body), false);
'''))
check('the Cursor rule matches AGENTS.md', (ROOT / 'AGENTS.md').read_text().split('---\n\n', 1)[1] == (ROOT / 'cursor/leadboxer.mdc').read_text().split('---\n\n', 1)[1])
json.loads((ROOT / 'mcp/mcp.json').read_text())

if '--no-links' not in sys.argv:
    text = '\n'.join(f.read_text() for f in ROOT.rglob('*.md*') if '.git' not in f.parts and 'node_modules' not in f.parts)
    links = {u.rstrip('.,:') for u in re.findall(r'https://[^\s)`"\'<>\]]+', text)}
    # Examples and addresses that only answer to an API or MCP call.
    skip = re.compile(r'example\.com|/v1/|/mcp$|linkedin\.com/in/|^https://api\.leadboxer\.com$')
    links = sorted(u for u in links if not skip.search(u))
    get = lambda u: subprocess.run(['curl', '-sL', '-m', '25', '-o', '/dev/null', '-w', '%{http_code}', u], capture_output=True, text=True).stdout
    with ThreadPoolExecutor(8) as pool:
        for url, status in zip(links, pool.map(get, links)):
            check(f'link {url}', status == '200', status)

print(f'\n{len(failed)} failed' if failed else '\nThe kit is in order.')
sys.exit(1 if failed else 0)
