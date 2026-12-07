import { Component } from '@angular/core';
import { Encabezado } from '../componentes/encabezado';
import { Icono, NombreIcono } from '../componentes/icono';
import { Revelar } from '../componentes/revelar';

const REPO = 'https://github.com/azulls1/pulsofv/blob/main';

interface Documento { texto: string; ruta: string }

@Component({
  selector: 'app-metodologia',
  imports: [Encabezado, Icono, Revelar],
  template: `
    <app-encabezado titulo="Metodología del portal" icono="pila" etiqueta="Entrega">
      <span entrada>El portal se construyó con desarrollo guiado por especificaciones (Spec Kit) y planeación ágil (BMad). Spec Kit responde cómo y con qué evidencia;
        BMad, qué y por qué. Todo vive en el repositorio y se puede leer.</span>
    </app-encabezado>

    <h2 class="seccion">Dos capas que no se mezclan</h2>
    <section class="stagger-children grid gap-4 md:grid-cols-2">
      <article class="panel">
        <span class="etiqueta bg-acento-suave text-pine">Capa A · el documento</span>
        <h3 class="mt-3 font-display text-lg font-semibold text-forest">La propuesta académica</h3>
        <p class="mt-1 text-sm leading-relaxed text-evergreen">La Actividad 1 individual, ya entregada en Word y PDF. Su texto vive solo en <code>fuente/contenido.py</code>:
          de ahí salen el documento, el contenido del portal y la comprobación de cumplimiento. El portal no reescribe ni resume ese texto.</p>
      </article>
      <article class="panel">
        <span class="etiqueta bg-forest text-sobre-acento">Capa B · el portal</span>
        <h3 class="mt-3 font-display text-lg font-semibold text-forest">Este software</h3>
        <p class="mt-1 text-sm leading-relaxed text-evergreen">Presenta el documento y agrega el simulador del flujo y la evaluación en lote. Lo que agrega se rotula siempre
          como <strong class="text-forest">demostración del diseño</strong>: no es una prueba de concepto del documento ni sustituye su contenido.</p>
      </article>
    </section>

    <h2 class="seccion mt-8">El ciclo</h2>
    <ol class="grid gap-3 md:grid-cols-3" appRevelar>
      @for (p of ciclo; track p.t; let i = $index) {
        <li class="panel flex gap-3">
          <span class="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-forest font-display text-sm font-semibold text-sobre-acento">{{ i + 1 }}</span>
          <span><span class="block font-display text-lectura font-semibold text-forest">{{ p.t }}</span><span class="block text-xs leading-relaxed text-tenue">{{ p.x }}</span></span>
        </li>
      }
    </ol>

    @for (g of grupos; track g.titulo) {
      <h2 class="seccion mt-8">{{ g.titulo }}</h2>
      <section class="panel !p-0 overflow-hidden" appRevelar>
        <ul class="divide-y divide-fog/60">
          @for (d of g.docs; track d.ruta) {
            <li><a [href]="repo + '/' + d.ruta" target="_blank" rel="noopener noreferrer" class="group flex items-center gap-3 px-4 py-3 transition hover:bg-acento-suave/60">
              <span class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-acento-suave text-pine group-hover:bg-forest group-hover:text-sobre-acento"><app-icono [nombre]="g.icono" clase="h-4 w-4" /></span>
              <span class="flex-1 text-sm text-forest">{{ d.texto }}</span>
              <span class="font-mono text-micro text-tenue">{{ d.ruta }}</span></a></li>
          }
        </ul>
      </section>
    }
  `,
})
export class MetodologiaPagina {
  protected readonly repo = REPO;
  protected readonly ciclo = [
    { t: 'Constitución', x: 'Principios del portal y regla de las dos capas (versión 1.0.0).' },
    { t: 'Especificar y planear', x: 'Historias, requisitos, contrato de la API y modelo de datos antes de escribir código.' },
    { t: 'Tareas y verificación', x: 'Cada tarea se cierra con su prueba: pytest, compilación del frontend y comprobación de cumplimiento.' },
  ];
  protected readonly grupos: { titulo: string; icono: NombreIcono; docs: Documento[] }[] = [
    { titulo: 'Spec Kit · cómo y con qué evidencia', icono: 'escudo', docs: [
      { texto: 'Constitución del proyecto', ruta: '.specify/memory/constitution.md' },
      { texto: 'Especificación: historias de usuario y requisitos', ruta: 'specs/001-pulso-fv/spec.md' },
      { texto: 'Plan técnico y revisión de la constitución', ruta: 'specs/001-pulso-fv/plan.md' },
      { texto: 'Tareas', ruta: 'specs/001-pulso-fv/tasks.md' },
      { texto: 'Decisiones de investigación', ruta: 'specs/001-pulso-fv/research.md' },
      { texto: 'Modelo de datos', ruta: 'specs/001-pulso-fv/data-model.md' },
      { texto: 'Contrato de la API', ruta: 'specs/001-pulso-fv/contracts/api.md' },
    ] },
    { titulo: 'BMad · qué y por qué', icono: 'equipo', docs: [
      { texto: 'Resumen del producto', ruta: '_bmad-output/planning-artifacts/product-brief.md' },
      { texto: 'Requisitos del producto (PRD)', ruta: '_bmad-output/planning-artifacts/prd.md' },
      { texto: 'Arquitectura', ruta: '_bmad-output/planning-artifacts/architecture.md' },
      { texto: 'Épicas e historias', ruta: '_bmad-output/planning-artifacts/epics.md' },
      { texto: 'Estado del sprint', ruta: '_bmad-output/implementation-artifacts/sprint-status.yaml' },
    ] },
  ];
}
