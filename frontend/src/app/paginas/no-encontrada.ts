import { Location } from '@angular/common';
import { Component, inject } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Encabezado } from '../componentes/encabezado';

/** Página 404 del router: muestra la dirección pedida y ofrece la salida a Resumen y a las secciones principales. */
@Component({
  selector: 'app-no-encontrada',
  imports: [Encabezado, RouterLink],
  template: `
    <app-encabezado titulo="No encontramos esa página" icono="alerta" etiqueta="Error 404">
      <span entrada>La dirección que pediste no corresponde a ninguna sección del portal. Puede que esté mal escrita o que la sección ya no exista.</span>
    </app-encabezado>
    <section class="panel max-w-3xl animate-fadeInUp" aria-labelledby="h-pedida">
      <h2 id="h-pedida" class="seccion">Dirección pedida</h2>
      <p class="break-all rounded-lg bg-acento-suave px-3 py-2 font-mono text-sm text-forest" data-prueba="url-pedida">{{ pedida }}</p>
      <nav class="mt-6 flex flex-wrap gap-3" aria-label="Salidas">
        <a routerLink="/resumen" class="boton">Ir al Resumen</a>
        <a routerLink="/simulador" class="foco inline-flex items-center gap-2 rounded-lg border border-fog px-4 py-2 text-sm text-forest hover:border-forest">Abrir el simulador</a>
        <a routerLink="/entregables" class="foco inline-flex items-center gap-2 rounded-lg border border-fog px-4 py-2 text-sm text-forest hover:border-forest">Ver los entregables</a>
      </nav>
    </section>
  `,
})
export class NoEncontradaPagina {
  protected readonly pedida = inject(Location).path(true) || '/';
}
