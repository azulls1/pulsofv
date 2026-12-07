import { Component, computed, inject } from '@angular/core';
import { httpResource } from '@angular/common/http';
import { sinLanzar } from '../core/recursos';
import { RouterLink } from '@angular/router';
import { Encabezado } from '../componentes/encabezado';
import { Estado } from '../componentes/estado';
import { Icono } from '../componentes/icono';
import { Kpi } from '../componentes/kpi';
import { ContenidoServicio } from '../core/contenido';
import { Requisito } from '../core/modelos';

const GRUPOS: Record<string, string> = {
  'Mínimos': 'Contenidos mínimos del enunciado', C1: 'C1 · Problema y sector', C2: 'C2 · Plausibilidad de la IA', C3: 'C3 · Recursos y herramientas',
  C4: 'C4 · Arquitectura', C5: 'C5 · Coherencia, formato y referencias', Portal: 'Portal',
};

@Component({
  selector: 'app-cumplimiento',
  imports: [Encabezado, Estado, Icono, Kpi, RouterLink],
  template: `
    <app-encabezado titulo="Cumplimiento del enunciado y la rúbrica" icono="escudo" etiqueta="Entrega">
      <span entrada>Cada requisito se comprueba en el servidor contra el texto del portal y el .docx y el .pdf entregados: los doce contenidos mínimos, el lienzo,
        las herramientas, la figura, las referencias APA, la extensión y el formato. Nada se marca a mano.</span>
    </app-encabezado>

    <app-estado [cargando]="q.isLoading()" [conDatos]="q.hasValue()" [error]="q.error()" [vacio]="!q.value()?.length" textoVacio="Todavía no hay requisitos disponibles." textoAccion="Cargar requisitos" (reintentar)="q.reload()">
      <section class="stagger-children grid grid-cols-2 gap-3 md:grid-cols-4" aria-label="Resumen">
        <app-kpi etiqueta="Comprobaciones" [valor]="cumplidos() + '/' + total()" detalle="en verde" icono="escudo" />
        <app-kpi etiqueta="Contenidos mínimos" valor="12" detalle="que pide el enunciado" icono="lista" />
        <app-kpi etiqueta="Extensión" valor="10 págs." detalle="máximo del enunciado" icono="archivo" />
        <app-kpi etiqueta="Formato" valor="Calibri 12" detalle="interlineado 1.5" icono="texto" />
      </section>

      @for (g of grupos(); track g.id) {
        <h2 class="seccion mt-8">{{ g.titulo }}</h2>
        <section class="panel !p-0 overflow-hidden">
          <ul class="divide-y divide-fog/60">
            @for (x of g.items; track x.id) {
              <li class="flex flex-wrap items-start gap-3 px-4 py-3">
                <app-icono [nombre]="x.cumplido ? 'checkCirculo' : 'alerta'" clase="mt-0.5 h-5 w-5 shrink-0 {{ x.cumplido ? 'text-bien' : 'text-mal' }}" />
                <span class="min-w-0 flex-1">
                  <span class="flex flex-wrap items-baseline gap-2"><span class="font-mono text-etiqueta text-tenue">{{ x.id }}</span><span class="font-medium text-forest">{{ x.texto }}</span></span>
                  @if (x.cumplido && x.aviso) { <span class="block text-xs font-medium text-aviso">Aviso informativo</span> }
                  <span class="block text-xs text-tenue">{{ x.evidencia }}</span>
                </span>
                <a [routerLink]="x.ruta" class="font-mono text-etiqueta text-forest underline underline-offset-2">ver en el portal</a>
              </li>
            }
          </ul>
        </section>
      }

      @if (c.value(); as k) {
        <h2 class="seccion mt-8">Rúbrica del enunciado</h2>
        <section class="panel overflow-x-auto !p-0">
          <table class="tabla min-w-[34rem]">
            <thead><tr><th>Criterio</th><th>Descripción</th><th class="!text-right">Puntos</th><th class="!text-right">Peso</th></tr></thead>
            <tbody>
              @for (x of k.enunciado.rubrica; track x.criterio) {
                <tr><td class="font-mono text-xs text-forest">{{ x.criterio }}</td><td class="text-evergreen">{{ x.descripcion }}</td>
                  <td class="text-right font-mono">{{ x.puntos }}</td><td class="text-right font-mono">{{ x.peso }} %</td></tr>
              }
            </tbody>
          </table>
        </section>
        <p class="mt-2 text-xs text-tenue">{{ k.enunciado.extension }} {{ k.enunciado.fuera_de_alcance }}</p>
      }
    </app-estado>
  `,
})
export class CumplimientoPagina {
  protected readonly q = sinLanzar(httpResource<Requisito[]>(() => '/api/cumplimiento'));
  protected readonly c = inject(ContenidoServicio).recurso;
  protected readonly total = computed(() => this.q.value()?.length ?? 0);
  protected readonly cumplidos = computed(() => (this.q.value() ?? []).filter((x) => x.cumplido).length);
  protected readonly grupos = computed(() => {
    const por = new Map<string, Requisito[]>();
    for (const x of this.q.value() ?? []) por.set(x.criterio, [...(por.get(x.criterio) ?? []), x]);
    return [...por.entries()].map(([id, items]) => ({ id, titulo: GRUPOS[id] ?? id, items }));
  });
}
