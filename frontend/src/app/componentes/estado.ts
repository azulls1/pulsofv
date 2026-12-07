import { Component, input, output } from '@angular/core';

/**
 * Estados de una lectura remota. Al actualizar se conserva el contenido que ya cargó.
 */
@Component({
  selector: 'app-estado',
  template: `
    @if (error()) {
      <div class="panel mb-3 flex flex-col items-start gap-3 border-mal/40 bg-mal-suave" role="alert">
        <p class="font-medium text-mal">{{ conDatos() ? 'No se pudieron actualizar los datos.' : 'No se pudieron cargar los datos.' }}</p>
        <p class="text-sm text-tenue">{{ mensaje() }}</p>
        <button type="button" class="boton" (click)="reintentar.emit()">Reintentar</button>
      </div>
    } @else if (cargando() && conDatos()) {
      <p class="mb-3 text-sm text-tenue" role="status">Actualizando…</p>
    } @else if (cargando()) {
      <div class="grid gap-3" aria-busy="true" aria-live="polite">
        <span class="sr-only">Cargando…</span>
        @for (i of [1, 2, 3]; track i) {
          <div class="h-20 animate-pulse rounded-xl bg-borde/60"></div>
        }
      </div>
    } @else if (vacio()) {
      <div class="panel flex flex-col items-start gap-3" role="status">
        <p class="text-sm text-tenue">{{ textoVacio() }}</p>
        <button type="button" class="boton" (click)="reintentar.emit()">{{ textoAccion() }}</button>
      </div>
    }
    @if (conDatos() && !vacio()) {
      <ng-content />
    }
  `,
})
export class Estado {
  readonly cargando = input(false);
  readonly error = input<unknown>(null);
  readonly conDatos = input(false);
  readonly vacio = input(false);
  readonly textoVacio = input('Todavía no hay datos cargados.');
  readonly textoAccion = input('Volver a cargar');
  readonly reintentar = output<void>();

  protected mensaje() {
    const e = this.error() as { status?: number; error?: { detail?: string }; message?: string } | null;
    if (!e) return '';
    if (e.status === 0) return 'El servidor no responde. Revisa tu conexión.';
    return typeof e.error?.detail === 'string' ? e.error.detail : 'Inténtalo de nuevo en un momento.';
  }
}
