import { Component, computed, inject } from '@angular/core';
import { Encabezado } from '../componentes/encabezado';
import { Estado } from '../componentes/estado';
import { ContenidoServicio } from '../core/contenido';

interface Ref { segmentos: { texto: string; cursiva: boolean }[]; url: string | null }

@Component({
  selector: 'app-referencias',
  imports: [Encabezado, Estado],
  template: `
    <app-encabezado titulo="Referencias" icono="libro" etiqueta="C5 · Referencias adecuadas">
      <span entrada>Las referencias del documento en formato APA 7, en orden alfabético. Cada una está citada en el texto.</span>
    </app-encabezado>

    <app-estado [cargando]="r.isLoading()" [conDatos]="r.hasValue()" [error]="r.error()" [vacio]="!refs().length" textoVacio="Todavía no hay referencias disponibles." textoAccion="Cargar referencias" (reintentar)="r.reload()">
      <ol class="panel grid gap-3" aria-label="Lista de referencias">
        @for (x of refs(); track $index) {
          <li class="border-b border-fog/60 pb-3 pl-8 -indent-8 text-sm leading-relaxed text-evergreen last:border-b-0 last:pb-0">
            @for (segmento of x.segmentos; track $index) {
              @if (segmento.cursiva) { <em>{{ segmento.texto }}</em> } @else { <ng-container>{{ segmento.texto }}</ng-container> }
            }
            @if (x.url) { &ngsp;<a [href]="x.url" target="_blank" rel="noopener noreferrer" class="wrap-anywhere font-mono text-xs text-forest underline underline-offset-2">{{ x.url }}</a> }
          </li>
        }
      </ol>
    </app-estado>
  `,
})
export class ReferenciasPagina {
  protected readonly r = inject(ContenidoServicio).recurso;
  protected readonly refs = computed<Ref[]>(() => (this.r.value()?.referencias ?? []).map((t) => {
    const m = t.match(/\s(https?:\/\/\S+)$/);
    const texto = m ? t.slice(0, m.index) : t;
    return {
      segmentos: texto.split('*').map((segmento, i) => ({ texto: segmento, cursiva: i % 2 === 1 })),
      url: m?.[1] ?? null,
    };
  }));
}
