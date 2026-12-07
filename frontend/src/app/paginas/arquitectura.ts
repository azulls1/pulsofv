import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Encabezado } from '../componentes/encabezado';
import { Estado } from '../componentes/estado';
import { Figura } from '../componentes/figura';
import { Icono } from '../componentes/icono';
import { Revelar } from '../componentes/revelar';
import { ContenidoServicio } from '../core/contenido';

const CAPAS = [
  { n: 'Canales', t: 'Centro de contacto, correo, formulario web y aplicación de la fuerza de ventas', icono: 'mensaje' },
  { n: 'Procesamiento con IA', t: 'Transcripción, datos personales, triaje, extracción y borrador', icono: 'chip' },
  { n: 'Decisión humana', t: 'El especialista acepta, corrige o rechaza en la base de seguridad', icono: 'persona' },
  { n: 'Gobierno', t: 'Monitoreo de modelos, plazos, precisión y deriva', icono: 'escudo' },
] as const;

@Component({
  selector: 'app-arquitectura',
  imports: [Encabezado, Estado, Figura, Icono, Revelar, RouterLink],
  template: `
    <app-encabezado titulo="Arquitectura de alto nivel y flujo" icono="capas" etiqueta="C4 · Arquitectura · 20 %">
      <span entrada>La Figura 1 del documento y los seis pasos del flujo, de que llega una comunicación a que un especialista decide.</span>
    </app-encabezado>

    <app-estado [cargando]="r.isLoading()" [conDatos]="r.hasValue()" [error]="r.error()" [vacio]="!r.hasValue()" (reintentar)="r.reload()">
      @if (r.value(); as c) {
        <section class="panel border-l-4 border-l-forest" appRevelar>
          <p class="text-lectura leading-relaxed text-evergreen">{{ c.arquitectura_intro }}</p>
        </section>

        <h2 class="seccion mt-8">El flujo en seis pasos</h2>
        <ol class="grid gap-3" aria-label="Los seis pasos del documento" appRevelar>
          @for (p of c.flujo; track $index; let i = $index) {
            <li class="panel flex gap-4">
              <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-forest font-display text-sm font-semibold text-sobre-acento">{{ i + 1 }}</span>
              <p class="text-lectura leading-relaxed text-evergreen">
                @if (c.actores_flujo?.[i]; as actor) { <strong>{{ actor }}</strong>&ngsp; }{{ p }}
              </p>
            </li>
          }
        </ol>

        <h2 class="seccion mt-8">Figura 1 · Arquitectura conceptual de Pulso FV</h2>
        <figure class="panel group !p-2" appRevelar>
          <button type="button" class="block w-full cursor-zoom-in overflow-hidden rounded-lg bg-panel" (click)="ampliada.set(true)" aria-label="Ampliar la Figura 1">
            <img src="/figuras/arquitectura.png" alt="Flujo de Pulso FV con pasos a cargo del sistema, la IA y una persona. Incluye muestreo humano, comprobación de duplicados y retorno del reentrenamiento al paso 3 de triaje."
                 class="w-full transition duration-700 group-hover:scale-[1.01]" loading="lazy" />
          </button>
          <figcaption class="flex flex-wrap items-center justify-between gap-2 px-2 pb-1 pt-3 text-xs text-tenue">
            <span>Arquitectura conceptual de Pulso FV: quién actúa en cada paso.</span>
            <a href="/figuras/arquitectura.png" target="_blank" rel="noopener" class="text-forest underline underline-offset-2">Abrir la imagen</a>
          </figcaption>
        </figure>
        @if (ampliada()) {
          <div class="fixed inset-0 z-(--capa-salto) flex items-center justify-center bg-forest/70 p-4 backdrop-blur-sm animate-fadeIn" role="dialog" aria-modal="true"
               aria-label="Figura 1 ampliada" tabindex="-1" (click)="ampliada.set(false)" (keydown.escape)="ampliada.set(false)">
            <figure class="max-h-full max-w-6xl overflow-auto rounded-xl bg-panel p-3 animate-scaleIn" (click)="$event.stopPropagation()">
              <img src="/figuras/arquitectura.png" alt="Figura 1 ampliada" class="w-full" />
              <button type="button" class="boton mt-3" (click)="ampliada.set(false)"><app-icono nombre="x" clase="h-4 w-4" /> Cerrar</button>
            </figure>
          </div>
        }

        <section class="stagger-children mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-4" aria-label="Capas">
          @for (k of capas; track k.n; let i = $index) {
            <article class="panel group flex flex-col gap-2 transition hover:-translate-y-0.5">
              <span class="flex items-center gap-2">
                <span class="flex h-8 w-8 items-center justify-center rounded-lg bg-acento-suave text-pine transition group-hover:bg-forest group-hover:text-sobre-acento">
                  <app-icono [nombre]="k.icono" clase="h-4 w-4" /></span>
                <span class="font-mono text-micro uppercase tracking-seccion text-tenue">Capa {{ i + 1 }}</span>
              </span>
              <h3 class="font-display text-lectura font-semibold text-forest">{{ k.n }}</h3>
              <p class="text-xs leading-relaxed text-tenue">{{ k.t }}</p>
            </article>
          }
        </section>

        <h2 class="seccion mt-8">La línea de entrada de casos, estación por estación</h2>
        <p class="mb-3 max-w-3xl text-sm text-tenue">Los nueve pasos del flujo como estaciones de una banda: avanza de una en una y mira dónde propone la IA y dónde decide una persona.</p>
        <app-figura carpeta="anatomia-flujo" titulo="La línea de entrada de casos de Pulso FV: nueve estaciones, una por paso del flujo" alto="62rem"
                    pie="Figura interactiva · usa las flechas del teclado para avanzar de estación" />

        <section class="panel mt-6 flex flex-wrap items-center justify-between gap-4 bg-acento-suave" appRevelar>
          <p class="max-w-2xl text-sm text-evergreen">El simulador recorre estos seis pasos con un reporte sintético y muestra, en cada uno, lo que haría la herramienta
            de mercado. El paso 4 se despliega en cinco: entidades, criterios mínimos, gravedad, duplicado y plazo.</p>
          <a routerLink="/simulador" class="boton"><app-icono nombre="simulacion" clase="h-4 w-4" /> Probar el flujo</a>
        </section>
      }
    </app-estado>
  `,
})
export class ArquitecturaPagina {
  protected readonly r = inject(ContenidoServicio).recurso;
  protected readonly capas = CAPAS;
  protected readonly ampliada = signal(false);
}
