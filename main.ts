// Entry program: place the front-page image held beside this file into
// the output directory named by MAKEFUN_OUTPUT_DIR (default /output).
// The copy is byte-for-byte, so repeated runs produce identical output.
import { copyFileSync, mkdirSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outputDir = resolve(process.env.MAKEFUN_OUTPUT_DIR ?? "/output");
const destination = join(outputDir, "entry.png");

let sourceSize = 0;
try {
  sourceSize = statSync(source).size;
} catch {
  throw new Error("entry.png is missing beside main.ts");
}
if (sourceSize === 0) {
  throw new Error("entry.png beside main.ts is empty");
}

mkdirSync(outputDir, { recursive: true });
copyFileSync(source, destination);
