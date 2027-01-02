// Single-consumer queue with durable file receipts, disposable lab only.
const fs = require('node:fs');
const net = require('node:net');
const readline = require('node:readline');
const input = readline.createInterface({input: process.stdin});
async function execute([port, action, n]) {
  if (action === 'ping') return [1];
  if (!Number.isInteger(port) || port < 1024 || port > 65535) throw Error('port');
  const start = performance.now();
  const status = await new Promise((resolve) => {
    const s = net.connect(port, '127.0.0.1');
    s.setTimeout(400);
    s.once('timeout', () => {resolve(3); s.destroy();});
    s.once('error', err => resolve(err.code === 'ECONNREFUSED' ? 2 : 1));
    s.once('data', b => {resolve(b[0] === 89 ? 0 : 1); s.destroy();});
    s.once('end', () => resolve(1));
  });
  const elapsed = performance.now() - start;
  if (status) return [null, status, elapsed, 0, 0];
  if (action === 'deny') return [null, 0, elapsed, 1, 0];
  const fd = fs.openSync('receipt', 'w');
  try {
    fs.writeFileSync(fd, String(n * 2).padEnd(8192));
    fs.fsyncSync(fd);
  } finally {fs.closeSync(fd);}
  const result = Number(fs.readFileSync('receipt','ascii'));
  return [result + Number(action === 'wrong'), 0, elapsed, 0, 8192];
}
(async () => {
  for await (const line of input) console.log(JSON.stringify(await execute(JSON.parse(line))));
})();
