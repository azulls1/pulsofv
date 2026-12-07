/** Lógica pura de los reintentos de lecturas transitorias (sin dependencias, para probarla con `node --test`). */

/** Cuántas veces se reintenta una lectura que falló por algo transitorio (429 o 503). */
export const MAX_REINTENTOS = 2;
/** Espera del primer reintento; el siguiente espera el doble. */
export const ESPERA_BASE_MS = 600;
/** Ninguna espera pasa de esto, aunque el servidor pida más con Retry-After. */
export const ESPERA_TOPE_MS = 5000;

/** Códigos que valen la pena reintentar: demasiadas peticiones y servicio no disponible. */
export const ES_TRANSITORIO = (status: number) => status === 429 || status === 503;

/**
 * Milisegundos que hay que esperar antes del reintento número `intento` (1, 2…), o `null` si ya no se reintenta.
 * `retryAfter` es el valor de la cabecera `Retry-After` en segundos, si el servidor la mandó.
 */
export function esperaReintento(status: number, intento: number, retryAfter?: string | null): number | null {
  if (!ES_TRANSITORIO(status) || intento < 1 || intento > MAX_REINTENTOS) return null;
  const pedido = retryAfter && /^\d+$/.test(retryAfter.trim()) ? Number(retryAfter.trim()) * 1000 : 0;
  return Math.min(ESPERA_TOPE_MS, Math.max(pedido, ESPERA_BASE_MS * 2 ** (intento - 1)));
}
