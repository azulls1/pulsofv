import { Routes } from '@angular/router';

const t = (s: string) => `${s} · Pulso FV`;

export const routes: Routes = [
  { path: '', pathMatch: 'full', redirectTo: 'resumen' },
  { path: 'resumen', title: t('Resumen'), loadComponent: () => import('./paginas/resumen').then((m) => m.ResumenPagina) },
  { path: 'propuesta', title: t('Introducción y problema'), loadComponent: () => import('./paginas/propuesta').then((m) => m.PropuestaPagina) },
  { path: 'lienzo', title: t('Lienzo del caso de uso'), loadComponent: () => import('./paginas/lienzo').then((m) => m.LienzoPagina) },
  { path: 'herramientas', title: t('Herramientas del mercado'), loadComponent: () => import('./paginas/herramientas').then((m) => m.HerramientasPagina) },
  { path: 'arquitectura', title: t('Arquitectura y flujo'), loadComponent: () => import('./paginas/arquitectura').then((m) => m.ArquitecturaPagina) },
  { path: 'simulador', title: t('Probar el flujo'), loadComponent: () => import('./paginas/simulador').then((m) => m.SimuladorPagina) },
  { path: 'regulacion', title: t('Regulación y ética'), loadComponent: () => import('./paginas/regulacion').then((m) => m.RegulacionPagina) },
  { path: 'plan', title: t('Plan y conclusiones'), loadComponent: () => import('./paginas/plan').then((m) => m.PlanPagina) },
  { path: 'referencias', title: t('Referencias'), loadComponent: () => import('./paginas/referencias').then((m) => m.ReferenciasPagina) },
  { path: 'cumplimiento', title: t('Cumplimiento'), loadComponent: () => import('./paginas/cumplimiento').then((m) => m.CumplimientoPagina) },
  { path: 'metodologia', title: t('Metodología'), loadComponent: () => import('./paginas/metodologia').then((m) => m.MetodologiaPagina) },
  { path: 'entregables', title: t('Entregables'), loadComponent: () => import('./paginas/entregables').then((m) => m.EntregablesPagina) },
  { path: '**', title: t('Página no encontrada'), loadComponent: () => import('./paginas/no-encontrada').then((m) => m.NoEncontradaPagina) },
];
