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
      <span entrada>La Tabla 2 presenta los ocho servicios y productos comerciales, su técnica o función y la razón de elegirlos.</span>
    </app-encabezado>

    <app-estado [cargando]="r.isLoading()" [conDatos]="r.hasValue()" [error]="r.error()" [vacio]="!r.hasValue()" (reintentar)="r.reload()">
      @if (r.value(); as c) {
        <section class="stagger-children grid grid-cols-2 gap-3 md:grid-cols-4" aria-label="Cifras">
          <app-kpi etiqueta="Herramientas" [valor]="'' + c.herramientas.length" detalle="servicios y productos de mercado" icono="chip" />
          <app-kpi etiqueta="Técnicas o funciones" [valor]="'' + tecnicas()" detalle="de voz a gobierno de modelos" icono="capas" />
          <app-kpi etiqueta="A medida" valor="0" detalle="desarrollos ad hoc" icono="codigo" />
          <app-kpi etiqueta="Alternativas" valor="AWS · Google" detalle="equivalentes de nube" icono="nube" />
        </section>

        <section class="panel mt-6 border-l-4 border-l-forest" appRevelar>
          <p class="text-lectura leading-relaxed text-evergreen">{{ c.herramientas_intro }}</p>
        </section>

        <h2 id="tabla-herramientas" class="seccion mt-8">Tabla 2 · Servicios y productos de mercado que componen la solución, con su técnica de IA</h2>
        <section class="panel overflow-x-auto !p-0" tabindex="0" aria-labelledby="tabla-herramientas">
          <table class="tabla min-w-[36rem]" aria-labelledby="tabla-herramientas">
            <thead>
              <tr>
                <th scope="col" class="w-1/4">Servicio o producto</th>
                <th scope="col" class="w-1/4">Técnica de IA o función</th>
                <th scope="col">Uso en la propuesta y por qué se elige</th>
              </tr>
            </thead>
            <tbody>
              @for (h of c.herramientas; track h.nombre; let i = $index) {
                <tr>
                  <td>
                    <span class="flex items-start gap-2 font-medium text-forest">
                      <app-icono [nombre]="icono(i)" clase="h-5 w-5 shrink-0 text-pine" />{{ h.nombre }}
                    </span>
                    @let enlaces = pasos(h.nombre);
                    @if (enlaces.length) {
                      <span class="mt-2 flex flex-wrap items-center gap-2 text-xs text-tenue">
                        <span>En el simulador</span>
                        @for (p of enlaces; track p) {
                          <a routerLink="/simulador" [attr.aria-label]="'Ver el paso ' + p + ' en el simulador'"
                             class="rounded-full bg-forest px-2 py-0.5 font-mono text-etiqueta text-sobre-acento">{{ p }}</a>
                        }
                      </span>
                    }
                  </td>
                  <td class="text-evergreen">{{ h.tecnica ?? h.categoria }}</td>
                  <td class="text-evergreen">{{ h.descripcion }}</td>
                </tr>
              }
            </tbody>
          </table>
        </section>
      }
    </app-estado>
  `,
})
export class HerramientasPagina {
  protected readonly r = inject(ContenidoServicio).recurso;
  protected readonly tecnicas = computed(() => new Set((this.r.value()?.herramientas ?? []).map((h) => h.tecnica ?? h.categoria)).size);
  private readonly iconos = ['audio', 'escudo', 'etiqueta', 'termometro', 'texto', 'libro', 'datos', 'grafica'] as const;
  protected icono(i: number) { return this.iconos[i] ?? 'chip'; }
  protected pasos(nombre: string) { return PASOS[nombre] ?? []; }
}
