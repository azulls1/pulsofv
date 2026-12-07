import { Component, inject } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Encabezado } from '../componentes/encabezado';
import { Estado } from '../componentes/estado';
import { Icono } from '../componentes/icono';
import { Revelar } from '../componentes/revelar';
import { ContenidoServicio } from '../core/contenido';

@Component({
  selector: 'app-propuesta',
  imports: [Encabezado, Estado, Icono, Revelar, RouterLink],
  template: `
    <app-encabezado titulo="Introducción y problema de negocio" icono="archivo" etiqueta="C1 · Problema y sector · 10 %">
      <span entrada>Farmacovigilancia en un laboratorio farmacéutico mexicano hipotético: el contexto regulatorio, el problema que
        resuelve la IA y el valor que aporta. El texto es el del documento entregado.</span>
    </app-encabezado>

    <app-estado [cargando]="r.isLoading()" [conDatos]="r.hasValue()" [error]="r.error()" [vacio]="!r.hasValue()" (reintentar)="r.reload()">
      @if (r.value(); as c) {
        <h2 class="seccion">1 · Introducción y contexto de negocio</h2>
        <section class="panel grid gap-4" appRevelar>
          @for (p of c.introduccion; track $index) { <p class="text-lectura leading-relaxed text-evergreen">{{ p }}</p> }
        </section>

        <h2 class="seccion mt-8">2 · Problema de negocio</h2>
        <section class="panel grid gap-4" appRevelar>
          @for (p of c.problema; track $index) { <p class="text-lectura leading-relaxed text-evergreen">{{ p }}</p> }
        </section>

        <section class="panel mt-6 border-l-4 border-l-forest" appRevelar>
          <h2 class="seccion">Propuesta de valor</h2>
          <p class="text-lectura leading-relaxed text-evergreen">{{ c.valor }}</p>
        </section>

        <h2 class="seccion mt-8">Resumen ejecutivo</h2>
        <section class="panel grid gap-4" appRevelar>
          @for (p of c.resumen; track $index) { <p class="text-lectura leading-relaxed text-evergreen">{{ p }}</p> }
        </section>

        <section class="panel mt-6 flex flex-wrap items-center justify-between gap-4 bg-acento-suave" appRevelar>
          <p class="max-w-2xl text-sm text-evergreen">{{ c.portada.aviso }}</p>
          <a routerLink="/simulador" class="boton"><app-icono nombre="simulacion" clase="h-4 w-4" /> Probar el flujo</a>
        </section>
      }
    </app-estado>
  `,
})
export class PropuestaPagina {
  protected readonly r = inject(ContenidoServicio).recurso;
}
