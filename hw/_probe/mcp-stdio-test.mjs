// 用 node 以 stdio 方式探活 `lceda-pro --mcp stdio`（newline-delimited JSON-RPC 2.0）
import { spawn } from 'node:child_process';

const exe = 'E:\\jlc\\lceda-pro\\lceda-pro.exe';
const child = spawn(exe, ['--mcp', 'stdio'], { stdio: ['pipe', 'pipe', 'pipe'] });

let buf = '';
const pending = new Map();
child.stdout.on('data', (d) => {
  buf += d.toString('utf8');
  let i;
  while ((i = buf.indexOf('\n')) >= 0) {
    const line = buf.slice(0, i).trim();
    buf = buf.slice(i + 1);
    if (!line) continue;
    let msg;
    try { msg = JSON.parse(line); } catch { console.log('[non-json]', line.slice(0, 200)); continue; }
    if (msg.id !== undefined && pending.has(msg.id)) {
      pending.get(msg.id)(msg);
      pending.delete(msg.id);
    } else {
      console.log('[notify]', JSON.stringify(msg).slice(0, 200));
    }
  }
});
child.stderr.on('data', (d) => console.log('[stderr]', d.toString('utf8').slice(0, 300)));
child.on('error', (e) => console.log('[spawn error]', e.message));

let id = 0;
function rpc(method, params) {
  const myId = ++id;
  return new Promise((resolve, reject) => {
    pending.set(myId, resolve);
    child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id: myId, method, params }) + '\n');
    setTimeout(() => { if (pending.has(myId)) { pending.delete(myId); reject(new Error('timeout ' + method)); } }, 15000);
  });
}

try {
  const init = await rpc('initialize', {
    protocolVersion: '2025-06-18',
    capabilities: {},
    clientInfo: { name: 'probe-stdio', version: '0.0.1' },
  });
  console.log('initialize ->', JSON.stringify(init).slice(0, 400));

  const list = await rpc('tools/list', {});
  console.log('tools/list ->', (list.result?.tools || []).map((t) => t.name).join(', '));

  const doctor = await rpc('tools/call', { name: 'lceda-pro.call', arguments: { path: 'doctor', input: {} } });
  console.log('doctor ->', JSON.stringify(doctor).slice(0, 400));
} catch (e) {
  console.log('FAILED:', e.message);
} finally {
  child.kill();
  setTimeout(() => process.exit(0), 300);
}
