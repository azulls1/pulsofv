import { Component, computed, signal } from '@angular/core';
import { httpResource } from '@angular/common/http';
import { sinLanzar } from './core/recursos';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { Icono, NombreIcono } from './componentes/icono';
import { Requisito } from './core/modelos';

interface Enlace {
  ruta: string;
  texto: string;
  icono: NombreIcono;
  criterio?: string;
}

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, RouterLink, RouterLinkActive, Icono],
  templateUrl: './app.html',
})
export class App {
  protected readonly menuAbierto = signal(false);
  private readonly cumplimiento = sinLanzar(httpResource<Requisito[]>(() => '/api/cumplimiento'));
  /** Insignia del menú calculada desde la API, no escrita a mano. */
  protected readonly insignias = computed<Record<string, string>>(() => {
    const c = this.cumplimiento.value();
    const r: Record<string, string> = {};
    if (c) r['/cumplimiento'] = `${c.filter((q) => q.cumplido).length}/${c.length}`;
    return r;
  });
  protected readonly grupos: { titulo: string; enlaces: Enlace[] }[] = [
    { titulo: 'Principal', enlaces: [{ ruta: '/resumen', texto: 'Resumen', icono: 'inicio' }] },
    {
      titulo: 'La propuesta',
      enlaces: [
        { ruta: '/propuesta', texto: 'Introducción y problema', icono: 'archivo', criterio: 'C1' },
        { ruta: '/lienzo', texto: 'Lienzo', icono: 'cuadricula', criterio: 'C1' },
        { ruta: '/herramientas', texto: 'Herramientas', icono: 'chip', criterio: 'C3' },
        { ruta: '/arquitectura', texto: 'Arquitectura y flujo', icono: 'capas', criterio: 'C4' },
        { ruta: '/regulacion', texto: 'Regulación y ética', icono: 'balanza', criterio: 'C2' },
        { ruta: '/plan', texto: 'Plan y conclusiones', icono: 'diana', criterio: 'C5' },
        { ruta: '/referencias', texto: 'Referencias', icono: 'libro', criterio: 'C5' },
      ],
    },
    { titulo: 'En vivo', enlaces: [{ ruta: '/simulador', texto: 'Probar el flujo', icono: 'simulacion' }] },
    {
      titulo: 'Entrega',
      enlaces: [
        { ruta: '/cumplimiento', texto: 'Cumplimiento', icono: 'escudo' },
        { ruta: '/metodologia', texto: 'Metodología', icono: 'pila' },
        { ruta: '/entregables', texto: 'Entregables', icono: 'descarga' },
      ],
    },
  ];
}
