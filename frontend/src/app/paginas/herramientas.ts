import { Component, computed, inject } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Encabezado } from '../componentes/encabezado';
import { Estado } from '../componentes/estado';
import { Icono } from '../componentes/icono';
import { Kpi } from '../componentes/kpi';
import { Revelar } from '../componentes/revelar';
import { ContenidoServicio } from '../core/contenido';

/** En qué pasos del flujo actúa cada herramienta (los pasos son los del apartado 4 del documento). */
const PASOS: Record<string, string[]> = {
  'Azure AI Speech': ['2'],
  'Azure AI Language: PII': ['2'],
  'Azure AI Language: clasificación personalizada': ['3'],
  'Text Analytics for health': ['4.1'],
  'Azure OpenAI (salida estructurada)': ['4.2', '4.3'],
  'Diccionario MedDRA (licencia MSSO)': ['4.1'],
  'Base de seguridad (Oracle Argus Safety o equivalente)': ['4.4', '5'],
  'Azure Machine Learning y Power BI': ['6'],
};

@Component({
  selector: 'app-herramientas',
  imports: [Encabezado, Estado, Icono, Kpi, Revelar, RouterLink],
  template: `
    <app-encabezado titulo="Servicios y herramientas del mercado" icono="chip" etiqueta="C3 · Recursos y herramientas · 30 %">
      <span entrada>Ocho servicios y productos comerciales, ningún desarrollo a medida. Cada uno se muestra con el paso del flujo
        en el que actúa; el simulador enseña lo que haría en ese paso.</span>
    </app-encabezado>

    <app-estado [cargando]="r.isLoading()" [conDatos]="r.hasValue()" [error]="r.error()" [vacio]="!r.hasValue()" (reintentar)="r.reload()">
      @if (r.value(); as c) {
        <section class="stagger-children grid grid-cols-2 gap-3 md:grid-cols-4" aria-label="Cifras">
          <app-kpi etiqueta="Herramientas" [valor]="'' + c.herramientas.length" detalle="servicios y productos de mercado" icono="chip" />
          <app-kpi etiqueta="Categorías" [valor]="'' + categorias()" detalle="de voz a gobierno de modelos" icono="capas" />
          <app-kpi etiqueta="A medida" valor="0" detalle="desarrollos ad hoc" icono="codigo" />
          <app-kpi etiqueta="Alternativas" valor="AWS · Google" detalle="equivalentes de nube" icono="nube" />
        </section>

        <section class="panel mt-6 border-l-4 border-l-forest" appRevelar>
          <p class="text-lectura leading-relaxed text-evergreen">{{ c.herramientas_intro }}</p>
        </section>

        <h2 class="seccion mt-8">Tabla 2 · Servicios y productos</h2>
        <section class="stagger-children grid gap-4 md:grid-cols-2">
          @for (h of c.herramientas; track h.nombre; let i = $index) {
            <article class="panel group flex flex-col gap-3 transition hover:-translate-y-0.5">
              <header class="flex items-start justify-between gap-3">
                <span class="flex items-center gap-3">
                  <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-acento-suave text-pine transition group-hover:bg-forest group-hover:text-sobre-acento">
                    <app-icono [nombre]="icono(i)" clase="h-5 w-5" /></span>
                  <h3 class="font-display text-lectura font-semibold leading-tight text-forest">{{ h.nombre }}</h3>
                </span>
                <span class="etiqueta shrink-0 bg-acento-suave text-pine">{{ h.categoria }}</span>
              </header>
              <p class="text-sm leading-relaxed text-evergreen">{{ h.descripcion }}</p>
              <footer class="mt-auto flex flex-wrap items-center gap-2 border-t border-fog/60 pt-3 text-xs text-tenue">
                <span>Actúa en el paso</span>
                @for (p of pasos(h.nombre); track p) {
                  <a routerLink="/simulador" class="rounded-full bg-forest px-2 py-0.5 font-mono text-etiqueta text-sobre-acento">{{ p }}</a>
                }
              </footer>
            </article>
          }
        </section>
      }
    </app-estado>
  `,
})
export class HerramientasPagina {
  protected readonly r = inject(ContenidoServicio).recurso;
  protected readonly categorias = computed(() => new Set((this.r.value()?.herramientas ?? []).map((h) => h.categoria)).size);
  private readonly iconos = ['audio', 'escudo', 'etiqueta', 'termometro', 'texto', 'libro', 'datos', 'grafica'] as const;
  protected icono(i: number) { return this.iconos[i] ?? 'chip'; }
  protected pasos(nombre: string) { return PASOS[nombre] ?? []; }
}
