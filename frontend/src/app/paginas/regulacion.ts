import { Component, inject } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Encabezado } from '../componentes/encabezado';
import { Estado } from '../componentes/estado';
import { Icono } from '../componentes/icono';
import { Revelar } from '../componentes/revelar';
import { ContenidoServicio } from '../core/contenido';

@Component({
  selector: 'app-regulacion',
  imports: [Encabezado, Estado, Icono, Revelar, RouterLink],
  template: `
    <app-encabezado titulo="Regulación aplicable, ética y riesgos" icono="balanza" etiqueta="C2 · Plausibilidad de la IA · 20 %">
      <span entrada>La NOM-220, la LFPDPPP y las demás normas y guías que cita el documento, la ética de usar IA con datos de salud y los
        seis riesgos con su control. La IA asiste y la persona decide.</span>
    </app-encabezado>

    <app-estado [cargando]="r.isLoading()" [conDatos]="r.hasValue()" [error]="r.error()" [vacio]="!r.hasValue()" (reintentar)="r.reload()">
      @if (r.value(); as c) {
        <h2 class="seccion">Consideraciones regulatorias y éticas</h2>
        <section class="panel grid gap-4" appRevelar>
          @for (p of c.etica_intro; track $index) { <p class="text-lectura leading-relaxed text-evergreen">{{ p }}</p> }
        </section>

        <h2 class="seccion mt-8">Normas y guías que cita el documento</h2>
        <section class="stagger-children grid gap-4 md:grid-cols-2">
          @for (n of c.regulacion; track n.norma) {
            <article class="panel group flex flex-col gap-2 transition hover:-translate-y-0.5">
              <header class="flex items-start justify-between gap-3">
                <h3 class="font-display text-lectura font-semibold leading-tight text-forest">{{ n.norma }}</h3>
                <span class="etiqueta shrink-0 bg-acento-suave text-pine">{{ n.ambito }}</span>
              </header>
              <p class="text-sm leading-relaxed text-evergreen">{{ n.texto }}</p>
              <p class="mt-auto font-mono text-micro text-tenue">Referencia: {{ n.cita }}</p>
            </article>
          }
        </section>

        <h2 class="seccion mt-8">Tabla 3 · Riesgos y controles</h2>
        <section class="panel overflow-x-auto !p-0" appRevelar>
          <table class="tabla min-w-[36rem]">
            <thead><tr><th class="w-1/2">Riesgo</th><th>Control</th></tr></thead>
            <tbody>
              @for (x of c.riesgos; track x.riesgo) { <tr><td class="font-medium text-forest">{{ x.riesgo }}</td><td class="text-evergreen">{{ x.control }}</td></tr> }
            </tbody>
          </table>
        </section>

        <section class="panel mt-6 flex flex-wrap items-center justify-between gap-4 bg-acento-suave" appRevelar>
          <p class="max-w-2xl text-sm text-evergreen">En el simulador se ve cómo se materializan varios controles: los datos personales se ocultan, cada campo cita su
            fragmento, una instrucción escondida en el texto se trata como dato y la revisión humana nunca se omite.</p>
          <a routerLink="/simulador" class="boton"><app-icono nombre="simulacion" clase="h-4 w-4" /> Probar el flujo</a>
        </section>
      }
    </app-estado>
  `,
})
export class RegulacionPagina {
  protected readonly r = inject(ContenidoServicio).recurso;
}
