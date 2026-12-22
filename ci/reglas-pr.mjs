// Reglas de la pull request. Si una no se cumple, el control falla y no se puede integrar.
import { execFileSync } from 'node:child_process';

const base = process.env.BASE ?? 'origin/main';
const titulo = process.env.TITULO ?? '';
const patron = new RegExp(process.env.PATRON_TITULO ?? '^[A-Z][A-Z0-9]+-\\d+\\b');
const maxLineas = Number(process.env.MAX_LINEAS ?? 600);

const filas = execFileSync('git', ['diff', '--numstat', '--no-renames', `${base}...HEAD`], { encoding: 'utf8' })
  .split('\n')
  .filter(Boolean)
  .map((fila) => fila.split('\t'));

const lineas = filas.reduce((total, [nuevas, borradas]) => total + (Number(nuevas) || 0) + (Number(borradas) || 0), 0);
const archivos = filas.map((fila) => fila[2]);
const errores = [];

if (!patron.test(titulo)) {
  errores.push(`El título debe empezar por el ticket (por ejemplo ABC-123). Título actual: "${titulo}"`);
}
if (lineas > maxLineas) {
  errores.push(`La PR cambia ${lineas} líneas y el máximo es ${maxLineas}. Divídela.`);
}
const tocaCodigo = archivos.some((a) => a.includes('src/main/java/'));
const tocaTests = archivos.some((a) => a.includes('src/test/'));
if (tocaCodigo && !tocaTests && process.env.PERMITIR_SIN_TESTS !== 'true') {
  errores.push('Cambia código de producción sin tocar ningún test.');
}

if (errores.length > 0) {
  console.error(errores.map((e) => `- ${e}`).join('\n'));
  process.exit(1);
}
console.log(`Reglas de PR correctas (${lineas} líneas cambiadas).`);
