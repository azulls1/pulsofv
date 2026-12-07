// Aplica las migraciones del despliegue en PostgreSQL embebido y desechable, sin servidor ni credenciales.
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';

const require = createRequire(new URL('../frontend/package.json', import.meta.url));
const { PGlite } = require('@electric-sql/pglite');
const db = new PGlite();
const lectura = (archivo) => readFile(new URL('../' + archivo, import.meta.url), 'utf8');
const correr = async (archivo) => db.exec(await lectura(archivo));

try {
  await correr('scripts/sql/preparar-postgres.sql');
  await correr('db/migraciones/001_esquema.sql');
  await correr('scripts/sql/verificar-esquema.sql');
  const seguridad = (await lectura('db/migraciones/002_seguridad.sql')).replace(':app_password', "'prueba'");
  for (let pasada = 0; pasada < 2; pasada++) {
    await correr('db/migraciones/001_esquema.sql');
    await correr('db/migraciones/003_contenido.sql');
    await correr('db/catalogo_entregables.sql');
    await db.exec(seguridad);
    await correr('scripts/sql/verificar-permisos.sql');
  }
  console.log('PostgreSQL desechable: RLS desde la creación, migraciones repetibles, permisos, límites y reserva en verde');
} finally {
  await db.close();
}
