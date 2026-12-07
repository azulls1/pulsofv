import { Component, inject } from '@angular/core';
import { Encabezado } from '../componentes/encabezado';
import { Estado } from '../componentes/estado';
import { Icono } from '../componentes/icono';
import { Revelar } from '../componentes/revelar';
import { ContenidoServicio } from '../core/contenido';

@Component({
  selector: 'app-plan',
  imports: [Encabezado, Estado, Icono, Revelar],
  template: `
    <app-encabezado titulo="Plan a alto nivel, mejoras y conclusiones" icono="diana" etiqueta="C5 · Coherencia y conclusiones · 20 %">
      <span entrada>Cinco etapas sin fechas ni costos, los indicadores con los que se medirá el valor, las mejoras futuras y las conclusiones del documento.</span>
    </app-encabezado>

    <app-estado [cargando]="r.isLoading()" [conDatos]="r.hasValue()" [error]="r.error()" [vacio]="!r.hasValue()" (reintentar)="r.reload()">
      @if (r.value(); as c) {
        <section class="panel border-l-4 border-l-forest" appRevelar>
          <p class="text-lectura leading-relaxed text-evergreen">{{ c.plan_intro }}</p>
        </section>

        <h2 class="seccion mt-8">Implantación por etapas</h2>
        <ol class="stagger-children grid gap-3">
          @for (e of c.plan; track e.etapa) {
            <li class="panel flex gap-4">
              <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-forest font-display text-sm font-semibold text-sobre-acento">{{ $index + 1 }}</span>
              <span><h3 class="font-display text-lectura font-semibold text-forest">{{ e.etapa }}</h3>
                <p class="mt-1 text-sm leading-relaxed text-evergreen">{{ e.texto }}</p></span>
            </li>
          }
        </ol>

        <h2 class="seccion mt-8">Indicadores contra la línea base</h2>
        <section class="stagger-children grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          @for (i of c.indicadores; track i.nombre) {
            <article class="card-stat h-full">
              <p class="card-stat__label">Indicador</p>
              <p class="font-display text-lectura font-semibold text-forest">{{ i.nombre }}</p>
              <p class="card-stat__desc !whitespace-normal">{{ i.descripcion }}</p>
            </article>
          }
        </section>
        <p class="mt-2 text-xs text-tenue">El documento no promete cifras antes del piloto: el valor se medirá contra la línea base del proceso actual.</p>

        <h2 class="seccion mt-8">Mejoras futuras</h2>
        <ul class="grid gap-2 md:grid-cols-2" appRevelar>
          @for (m of c.mejoras; track $index) {
            <li class="panel flex gap-3 !p-4"><app-icono nombre="foco" clase="mt-0.5 h-5 w-5 shrink-0 text-pine" /><span class="text-sm leading-relaxed text-evergreen">{{ m }}</span></li>
          }
        </ul>

        <h2 class="seccion mt-8">Conclusiones</h2>
        <section class="panel border-l-4 border-l-forest grid gap-4" appRevelar>
          @for (p of c.conclusiones; track $index) { <p class="text-lectura leading-relaxed text-evergreen">{{ p }}</p> }
        </section>
      }
    </app-estado>
  `,
})
export class PlanPagina {
  protected readonly r = inject(ContenidoServicio).recurso;
}
