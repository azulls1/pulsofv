import { Component, computed } from '@angular/core';
import { httpResource } from '@angular/common/http';
import { sinLanzar } from '../core/recursos';
import { RouterLink } from '@angular/router';
import { Estado } from '../componentes/estado';
import { Icono, NombreIcono } from '../componentes/icono';
import { Kpi } from '../componentes/kpi';
import { Revelar } from '../componentes/revelar';
import { Resumen } from '../core/modelos';

@Component({
  selector: 'app-resumen',
  imports: [Estado, Icono, Kpi, Revelar, RouterLink],
  template: `
    <app-estado [cargando]="r.isLoading()" [conDatos]="r.hasValue()" [error]="r.error()" [vacio]="!r.hasValue()" (reintentar)="r.reload()">
      @if (r.value(); as d) {
        <section class="card-hero !p-6 !text-left sm:!p-10 animate-fadeInUp">
          <div class="pointer-events-none absolute inset-0 overflow-hidden" aria-hidden="true">
            <div class="orbe absolute -right-24 -top-24 h-72 w-72 rounded-full bg-pine/25 blur-3xl"></div>
            <div class="orbe orbe--lento absolute -bottom-28 left-16 h-64 w-64 rounded-full bg-moss/15 blur-3xl"></div>
          </div>
          <div class="relative grid gap-8 lg:grid-cols-[1fr_19rem] lg:items-end">
            <div>
              <span class="inline-flex items-center gap-2 rounded-full border border-sobre-acento/10 bg-panel/10 px-3 py-1 font-mono text-etiqueta text-sobre-acento/85">
                <span class="h-1.5 w-1.5 animate-pulse rounded-full bg-bien-claro"></span> Actividad 1 individual · {{ d.portada.alumno }}</span>
              <h1 class="mt-4 font-display text-3xl font-semibold leading-tight text-sobre-acento sm:text-4xl">{{ d.portada.titulo }}</h1>
              <p class="mt-4 max-w-2xl text-lectura leading-relaxed text-sobre-acento/75">{{ d.portada.subtitulo }}.
                <span class="text-sobre-acento">La IA no decide: estructura y prioriza; cada sugerencia muestra el texto que la justifica y siempre revisa un especialista.</span></p>
              <div class="mt-6 flex flex-wrap gap-3">
                <a routerLink="/simulador" class="inline-flex items-center gap-2 rounded-lg bg-panel px-5 py-2.5 text-sm font-semibold text-forest shadow-lg transition hover:-translate-y-0.5">
                  <app-icono nombre="simulacion" clase="h-4 w-4" /> Probar el flujo</a>
                <a routerLink="/lienzo" class="inline-flex items-center gap-2 rounded-lg border border-sobre-acento/25 px-5 py-2.5 text-sm text-sobre-acento transition hover:bg-panel/10">
                  <app-icono nombre="cuadricula" clase="h-4 w-4" /> Ver el lienzo</a>
                <a routerLink="/entregables" class="inline-flex items-center gap-2 rounded-lg border border-sobre-acento/25 px-5 py-2.5 text-sm text-sobre-acento transition hover:bg-panel/10">
                  <app-icono nombre="descarga" clase="h-4 w-4" /> Descargar el documento</a>
              </div>
            </div>
            <div class="rounded-xl border border-sobre-acento/10 bg-panel/5 p-4">
              <p class="mb-3 font-mono text-micro uppercase tracking-rotulo text-sobre-acento/70">La propuesta en tres ideas</p>
              <ul class="grid gap-3 text-sm">
                @for (v of ideas; track v.t; let i = $index) {
                  <li class="animate-slideInRight" [style.animation-delay.ms]="300 + i * 150">
                    <span class="font-mono text-micro text-sobre-acento/55">{{ v.t }}</span>
                    <span class="block text-sobre-acento">{{ v.x }}</span></li>
                }
              </ul>
            </div>
          </div>
        </section>

        <section class="stagger-children mt-6 grid grid-cols-2 gap-3 md:grid-cols-4 xl:grid-cols-6" aria-label="Cifras clave">
          <app-kpi etiqueta="Herramientas" [valor]="'' + d.n_herramientas" detalle="servicios de mercado" icono="chip" />
          <app-kpi etiqueta="Pasos del flujo" [valor]="'' + d.n_pasos" detalle="de la llegada a la decisión" icono="capas" />
          <app-kpi etiqueta="Casos de muestra" [valor]="'' + d.n_casos" detalle="sintéticos, para probar" icono="pastilla" />
          <app-kpi etiqueta="Referencias" [valor]="'' + d.n_referencias" detalle="APA 7, todas citadas" icono="libro" />
          <app-kpi etiqueta="Rúbrica" [valor]="d.cumplimiento.cumplidos + '/' + d.cumplimiento.total" detalle="comprobaciones en verde" icono="escudo" />
          <app-kpi etiqueta="Análisis hechos" [valor]="'' + d.analisis" detalle="en el simulador (sin texto)" icono="simulacion" />
        </section>

        <h2 class="seccion mt-8">Resumen ejecutivo</h2>
        <section class="panel grid gap-4" appRevelar>
          @for (p of d.resumen; track $index) { <p class="text-lectura leading-relaxed text-evergreen">{{ p }}</p> }
        </section>

        <section class="panel mt-6" appRevelar>
          <h2 class="seccion">Rúbrica · dónde está cada criterio</h2>
          <ul class="grid gap-1.5 md:grid-cols-2 xl:grid-cols-3">
            @for (c of criterios; track c.ruta) {
              <li><a [routerLink]="c.ruta" class="group flex items-center gap-3 rounded-lg px-2 py-2 transition hover:bg-acento-suave">
                <span class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-acento-suave text-pine group-hover:bg-forest group-hover:text-sobre-acento">
                  <app-icono [nombre]="c.icono" clase="h-4 w-4" /></span>
                <span class="flex-1 text-sm text-forest">{{ c.texto }}</span>
                <span class="font-mono text-micro text-tenue">{{ c.id }}</span></a></li>
            }
          </ul>
        </section>

        <section class="panel mt-6 bg-acento-suave" appRevelar>
          <p class="text-sm text-evergreen">{{ d.portada.aviso }}</p>
        </section>
      }
    </app-estado>
  `,
})
export class ResumenPagina {
  protected readonly r = sinLanzar(httpResource<Resumen>(() => '/api/resumen'));
  protected readonly ideas = [
    { t: 'La IA no decide', x: 'Estructura y prioriza; el especialista conserva la responsabilidad regulatoria.' },
    { t: 'Todo es trazable', x: 'Cada sugerencia muestra su evidencia y cada decisión queda registrada.' },
    { t: 'El valor se demuestra', x: 'Piloto en paralelo y línea base antes de prometer cifras.' },
  ];
  protected readonly criterios: { id: string; texto: string; ruta: string; icono: NombreIcono }[] = [
    { id: 'C1 · 10 %', texto: 'Problema de negocio y sector', ruta: '/propuesta', icono: 'archivo' },
    { id: 'C2 · 20 %', texto: 'Plausibilidad de la IA', ruta: '/simulador', icono: 'simulacion' },
    { id: 'C3 · 30 %', texto: 'Recursos y herramientas', ruta: '/herramientas', icono: 'chip' },
    { id: 'C4 · 20 %', texto: 'Arquitectura de alto nivel', ruta: '/arquitectura', icono: 'capas' },
    { id: 'C5 · 20 %', texto: 'Coherencia, conclusiones y referencias', ruta: '/plan', icono: 'libro' },
    { id: 'Regulación', texto: 'NOM-220, LFPDPPP y ética', ruta: '/regulacion', icono: 'balanza' },
  ];
}
