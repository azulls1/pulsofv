import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { retry, throwError, timer } from 'rxjs';
import { esperaReintento, MAX_REINTENTOS } from './espera-reintento';

/**
 * Reintenta, con espera acotada, las LECTURAS (GET a /api) que fallan por algo transitorio: 429 (demasiadas
 * peticiones) o 503 (servicio no disponible, p. ej. mientras arranca un contenedor nuevo). Las escrituras no se
 * reintentan: repetirlas podría duplicar un análisis, una evaluación o un paquete. Tras el último intento el error sigue su camino
 * y cada página lo muestra con su botón de reintento manual.
 */
export const reintentarLecturas: HttpInterceptorFn = (req, next) => {
  if (req.method !== 'GET' || !req.url.startsWith('/api/')) return next(req);
  return next(req).pipe(
    retry({
      count: MAX_REINTENTOS,
      delay: (error, intento) => {
        const espera = error instanceof HttpErrorResponse ? esperaReintento(error.status, intento, error.headers.get('Retry-After')) : null;
        return espera === null ? throwError(() => error) : timer(espera);
      },
    }),
  );
};
