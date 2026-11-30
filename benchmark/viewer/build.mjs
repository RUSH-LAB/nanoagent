// Bundles the viewer into dist/ (index.html, app.js, app.css and the theme's fonts), which view.py serves.
import {copyFileSync, mkdirSync, rmSync} from 'node:fs';
import * as esbuild from 'esbuild';

rmSync('dist', {recursive: true, force: true});
mkdirSync('dist');
await esbuild.build({
  entryPoints: ['src/app.jsx'],
  outfile: 'dist/app.js',
  bundle: true,
  format: 'esm',
  minify: true,
  jsx: 'automatic',
  loader: {'.woff2': 'file'},
  assetNames: '[name]',
  define: {'process.env.NODE_ENV': '"production"'},
  logLevel: 'warning',
});
copyFileSync('index.html', 'dist/index.html');
