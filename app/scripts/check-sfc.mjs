// Compile-checks every Vue SFC with the real compiler. Catches unbalanced
// tags and template syntax errors without round-tripping through the browser,
// where they surface as an opaque 500 from the dev server.
//
// Globs internally rather than relying on the shell: npm scripts run through
// cmd.exe on Windows, which does not expand `src/**/*.vue`.
import { parse, compileTemplate } from '@vue/compiler-sfc'
import fs from 'node:fs'
import path from 'node:path'

const ROOT = path.resolve(import.meta.dirname, '..', 'src')

function findVueFiles(dir) {
  const out = []
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name)
    if (entry.isDirectory()) out.push(...findVueFiles(full))
    else if (entry.name.endsWith('.vue')) out.push(full)
  }
  return out
}

const files = process.argv.length > 2 ? process.argv.slice(2) : findVueFiles(ROOT)

let failed = 0
for (const file of files) {
  const rel = path.relative(process.cwd(), file)
  try {
    const source = fs.readFileSync(file, 'utf8')
    const { descriptor, errors } = parse(source, { filename: file })
    if (errors.length) throw errors[0]
    if (descriptor.template) {
      const compiled = compileTemplate({
        source: descriptor.template.content,
        filename: file,
        id: 'check',
      })
      if (compiled.errors.length) throw compiled.errors[0]
    }
    console.log(`ok    ${rel}`)
  } catch (err) {
    failed++
    console.error(`FAIL  ${rel}\n      ${err.message || err}`)
  }
}

console.log(`\n${files.length - failed}/${files.length} SFCs compile`)
process.exit(failed ? 1 : 0)
