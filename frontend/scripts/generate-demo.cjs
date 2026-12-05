// Generate the fictional report from the actual Python domain (no copied arithmetic).
const { spawnSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '../..');
const target = path.join(root, 'frontend/public/customer-journeys.json');
const temp = target + '.tmp';
fs.rmSync(temp, { force: true });
const run = spawnSync(process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3'),
  ['-m', 'cardfit.customer_journeys', '--output', temp],
  { cwd: root, stdio: 'inherit', env: { ...process.env, PYTHONPATH: path.join(root, 'ml-service/src') } });
if (run.error || run.status !== 0) {
  fs.rmSync(temp, { force: true });
  console.error(run.error || 'Customer journey generation failed');
  process.exit(1);
}
fs.renameSync(temp, target);
