// Pruebas de la lógica de reintentos de lecturas: `node --test frontend/pruebas` (Node ≥ 24, sin dependencias).
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { ESPERA_BASE_MS, ESPERA_TOPE_MS, MAX_REINTENTOS, esperaReintento } from '../src/app/core/espera-reintento.ts';

test('solo 429 y 503 se reintentan', () => {
  for (const s of [429, 503]) assert.equal(esperaReintento(s, 1), ESPERA_BASE_MS);
  for (const s of [0, 200, 400, 401, 403, 404, 413, 422, 500, 502, 504]) assert.equal(esperaReintento(s, 1), null, String(s));
});

test('los reintentos están acotados y la espera crece al doble', () => {
  assert.equal(MAX_REINTENTOS, 2);
  assert.equal(esperaReintento(503, 1), ESPERA_BASE_MS);
  assert.equal(esperaReintento(503, 2), ESPERA_BASE_MS * 2);
  assert.equal(esperaReintento(503, 3), null);
  assert.equal(esperaReintento(503, 0), null);
});

test('Retry-After se respeta pero nunca pasa del tope', () => {
  assert.equal(esperaReintento(429, 1, '2'), 2000);
  assert.equal(esperaReintento(429, 1, '600'), ESPERA_TOPE_MS);
  assert.equal(esperaReintento(429, 1, '0'), ESPERA_BASE_MS);
  assert.equal(esperaReintento(429, 1, 'mañana'), ESPERA_BASE_MS);
  assert.equal(esperaReintento(429, 1, null), ESPERA_BASE_MS);
});
