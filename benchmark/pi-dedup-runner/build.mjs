// Builds the runner as one minified bundle, dist/index.js, that runs with plain node and needs no
// node_modules beside it, with what PI's read tool loads beside it to resize an image: its resize worker
// (dist/image-resize-worker.js) and Photon's WebAssembly (dist/photon_rs_bg.wasm, read from the bundle's folder).
import {execFileSync} from "node:child_process";
import {createHash} from "node:crypto";
import {copyFileSync, readFileSync} from "node:fs";
import {build} from "esbuild";

// The harness's version, which the runner reports: the release of PI the bundle holds, read from the package it
// bundles, and the code hash of src/ as benchmark/plugins.py's code_hash computes it (its git-tracked files, sorted,
// each its path in src/, \0, its bytes, \0; SHA-256's first 8 hex digits), so a changed cleaner is a new version.
const piVersion = JSON.parse(readFileSync("node_modules/@earendil-works/pi-coding-agent/package.json", "utf8")).version;
const tracked = execFileSync("git", ["ls-files", "-z", "--", "src"], {encoding: "utf8"}).split("\0").filter(Boolean).sort();
if (!tracked.length) throw new Error("src/ has no git-tracked files to hash: git add benchmark/pi-dedup-runner first");
const hashed = createHash("sha256");
for (const path of tracked) hashed.update(Buffer.concat([Buffer.from(`${path.slice("src/".length)}\0`), readFileSync(path), Buffer.from("\0")]));
const version = `${piVersion}+${hashed.digest("hex").slice(0, 8)}`;
const agent = "node_modules/@earendil-works/pi-coding-agent";

const common = {
  bundle: true,
  minify: true,
  platform: "node",
  format: "esm",
  target: "node22",
  logLevel: "warning",
  // Some SDKs pi-ai bundles require() Node's modules, which an ES module has no require for, and Photon reads
  // its WebAssembly from __dirname, which an ES module has not either.
  banner: {
    js: 'import{createRequire}from"node:module";import{dirname as __pi_dirname}from"node:path";import{fileURLToPath as __pi_path}from"node:url";'
      + "const require=createRequire(import.meta.url);const __dirname=__pi_dirname(__pi_path(import.meta.url));",
  },
};

await build({
  ...common,
  entryPoints: ["src/index.ts"],
  define: {PI_VERSION: JSON.stringify(version)},
  outfile: "dist/index.js",
});
await build({...common, entryPoints: [`${agent}/dist/utils/image-resize-worker.js`], outfile: "dist/image-resize-worker.js"});
copyFileSync(`${agent}/node_modules/@silvia-odwyer/photon-node/photon_rs_bg.wasm`, "dist/photon_rs_bg.wasm");
