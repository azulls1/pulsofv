import { Injectable } from '@angular/core';
import { httpResource } from '@angular/common/http';
import { sinLanzar } from './recursos';
import { Contenido } from './modelos';

/** El contenido del documento se pide una sola vez y lo comparten todas las páginas. */
@Injectable({ providedIn: 'root' })
export class ContenidoServicio {
  readonly recurso = sinLanzar(httpResource<Contenido>(() => '/api/contenido'));
}
