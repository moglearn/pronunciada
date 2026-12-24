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
// Emscripten's loader asks for Node's "module" package behind a check that is false in a browser; webpack
// tries to find it anyway and stops the build.
const loader = file.replace(/\.wasm$/, '.mjs');
const js = readFileSync(loader, 'utf8');
writeFileSync(loader, js.replace(/import\(\s*(["'])module\1\s*\)/g, 'import(/* webpackIgnore: true */ /* @vite-ignore */ "module")'));
console.log(`${file}: ${count} build path(s) replaced`);
