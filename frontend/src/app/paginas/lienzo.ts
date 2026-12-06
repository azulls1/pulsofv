import { Component, computed, inject } from '@angular/core';
import { Encabezado } from '../componentes/encabezado';
import { Estado } from '../componentes/estado';
import { Icono, NombreIcono } from '../componentes/icono';
import { Revelar } from '../componentes/revelar';
import { ContenidoServicio } from '../core/contenido';

const ICONOS: NombreIcono[] = ['equipo', 'rayo', 'chip', 'diana', 'persona', 'mensaje', 'usuarioCheck'];

@Component({
  selector: 'app-lienzo',
  imports: [Encabezado, Estado, Icono, Revelar],
  template: `
    <app-encabezado titulo="Lienzo del caso de uso" icono="cuadricula" etiqueta="C1 · Problema y sector · 10 %">
      <span entrada>Los siete elementos que pide el enunciado, tal como están en la Tabla 1 del documento: socios, actividades, recursos y
        herramientas de IA, valor añadido, clientes, canales y experiencia de cliente.</span>
    </app-encabezado>

    <app-estado [cargando]="r.isLoading()" [error]="r.error()" [vacio]="!r.hasValue()" (reintentar)="r.reload()">
      <section class="stagger-children grid gap-4 md:grid-cols-2 lg:grid-cols-6" aria-label="Lienzo">
        @for (e of elementos(); track e.elemento) {
          <article class="panel group relative flex flex-col gap-3 transition hover:-translate-y-0.5" [class]="e.ancho"
                   [class.card-hero]="e.destacado" [class.!text-left]="e.destacado">
            <header class="flex items-center gap-3">
              <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg transition"
                    [class]="e.destacado ? 'bg-white/15 text-white' : 'bg-acento-suave text-pine group-hover:bg-forest group-hover:text-white'">
                <app-icono [nombre]="e.icono" clase="h-5 w-5" /></span>
              <span>
                <span class="block font-mono text-[10px] uppercase tracking-[0.12em]" [class]="e.destacado ? 'text-white/60' : 'text-moss'">{{ e.numero }} de 7</span>
                <h2 class="font-display text-[15px] font-semibold leading-tight" [class]="e.destacado ? 'text-white' : 'text-forest'">{{ e.elemento }}</h2>
              </span>
            </header>
            <p class="text-sm leading-relaxed" [class]="e.destacado ? 'text-white/85' : 'text-evergreen'">{{ e.texto }}</p>
          </article>
        }
      </section>
      <p class="mt-4 text-xs text-tenue" appRevelar>Qué ocurre en cada elemento se puede ver en funcionamiento en
        <a href="/simulador" class="text-forest underline underline-offset-2">Probar el flujo</a>.</p>
    </app-estado>
  `,
})
export class LienzoPagina {
  protected readonly r = inject(ContenidoServicio).recurso;
  /** Cuadrícula de 6 columnas: la propuesta de valor ocupa el centro. */
  private readonly anchos = ['lg:col-span-2', 'lg:col-span-2', 'lg:col-span-2', 'lg:col-span-6', 'lg:col-span-2', 'lg:col-span-2', 'lg:col-span-2'];
  protected readonly elementos = computed(() =>
    (this.r.value()?.lienzo ?? []).map((e, i) => ({ ...e, numero: i + 1, icono: ICONOS[i] ?? 'cuadricula', ancho: this.anchos[i] ?? '', destacado: i === 3 })));
}
