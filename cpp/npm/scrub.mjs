// Replaces the build folder's absolute path inside the compiled module with a neutral one of the
// same length, so the published file does not carry the path of the machine that built it.
import { readFileSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
const file = process.argv[2] || 'pronunciada-module.wasm';
const text = readFileSync(file).toString('latin1');
let count = 0;
const out = text.replace(/\/(?:Users|home)\/[\x20-\x7e]*?\/(?:build[\w-]*|(?=[\w-]+-src\/))\/?/g, (m) => {
  count += 1;
  return '/build' + '/'.repeat(m.length - 6);
});
writeFileSync(file, Buffer.from(out, 'latin1'));
if (out.includes(homedir())) throw new Error(`${file} still holds a path of this machine`);
console.log(`${file}: ${count} build path(s) replaced`);
