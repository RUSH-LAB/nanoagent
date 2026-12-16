// Builds the runner as one minified bundle, dist/index.js, that runs with plain node and needs no
// node_modules beside it, with what PI's read tool loads beside it to resize an image: its resize worker
// (dist/image-resize-worker.js) and Photon's WebAssembly (dist/photon_rs_bg.wasm, read from the bundle's folder).
import {createHash} from "node:crypto";
import {copyFileSync, readFileSync} from "node:fs";
import {build} from "esbuild";

// The release of PI the bundle holds, read from the package it bundles: the runner reports it as the harness's version.
const piVersion = JSON.parse(readFileSync("node_modules/@earendil-works/pi-coding-agent/package.json", "utf8")).version;
const agent = "node_modules/@earendil-works/pi-coding-agent";
// pi-repl's version is PI's and the first 8 hex of src/repl.ts's SHA-256 (run.harness_version computes the same).
const replHash = createHash("sha256").update(readFileSync("src/repl.ts")).digest("hex").slice(0, 8);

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
  define: {PI_VERSION: JSON.stringify(piVersion), REPL_HASH: JSON.stringify(replHash)},
  outfile: "dist/index.js",
});
await build({...common, entryPoints: [`${agent}/dist/utils/image-resize-worker.js`], outfile: "dist/image-resize-worker.js"});
copyFileSync(`${agent}/node_modules/@silvia-odwyer/photon-node/photon_rs_bg.wasm`, "dist/photon_rs_bg.wasm");
