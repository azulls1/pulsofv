/** Tipos de las respuestas de la API (contrato en specs/001-pulso-fv/contracts/api.md). */

export interface Portada {
  universidad: string; programa: string; asignatura: string; actividad: string; titulo: string; subtitulo: string;
  alumno: string; profesora: string; fecha: string; aviso: string;
}
export interface ElementoLienzo { elemento: string; texto: string }
export interface Herramienta { nombre: string; categoria: string; tecnica?: string; descripcion: string }
export interface Riesgo { riesgo: string; control: string }
export interface Norma { norma: string; texto: string }
export interface Etapa { etapa: string; texto: string }
export interface Indicador { nombre: string; descripcion: string }
export interface CriterioRubrica { criterio: string; descripcion: string; puntos: number; peso: number }

export interface Contenido {
  portada: Portada;
  resumen: string[];
  introduccion: string[];
  problema: string[];
  valor: string;
  lienzo: ElementoLienzo[];
  herramientas_intro: string;
  herramientas: Herramienta[];
  arquitectura_intro: string;
  flujo: string[];
  actores_flujo?: string[];
  etica_intro: string[];
  riesgos: Riesgo[];
  regulacion: Norma[];
  plan_intro: string;
  plan: Etapa[];
  indicadores: Indicador[];
  mejoras: string[];
  conclusiones: string[];
  referencias: string[];
  enunciado: { minimos: string[]; extension: string; fuera_de_alcance: string; rubrica: CriterioRubrica[] };
  parametros: Record<string, number>;
  canales: Record<string, string>;
}

export interface Razon { aciertos: number; total: number; razon: number | null }
export interface MetricasEvaluacion {
  sensibilidad_triage: Razon; especificidad_triage: Razon; criterios_minimos: Razon; gravedad: Razon;
  duplicados: Razon; exactitud_por_campo: Razon;
}
export interface Resumen {
  portada: Portada; resumen: string[]; n_herramientas: number; n_pasos: number; n_referencias: number; n_casos: number;
  cumplimiento: { cumplidos: number; total: number }; analisis: number; evaluacion: MetricasEvaluacion | null;
}

export interface Requisito {
  id: string; criterio: string; texto: string; cumplido: boolean; aviso: boolean; evidencia: string; ruta: string;
}

/** Caso de muestra SINTÉTICO del simulador. */
export interface Caso { id: string; orden: number; canal: string; fecha_recepcion: string; titulo: string; texto: string }

export type EstadoItem = 'ok' | 'falta' | 'alerta' | 'info';
export interface Evidencia { texto: string; inicio: number; fin: number }
export interface ItemPaso { etiqueta: string; valor: string; estado: EstadoItem; evidencia: Evidencia | null }
export interface Paso {
  id: string; fase: number; numero: string; titulo: string; herramienta: string; estado: 'ok' | 'alerta' | 'omitido' | 'info';
  resumen: string; items: ItemPaso[]; notas: string[]; texto_documento: string | null; actor_documento?: string | null;
}
export interface ResumenAnalisis {
  veredicto_triage: 'posible_evento' | 'duda' | 'sin_evento'; puntaje_triage: number; hay_evento: boolean; caso_valido: boolean;
  criterios_faltantes: string[]; grave: boolean; nivel_gravedad: string; posible_duplicado: boolean; plazo_estado: string;
  fecha_limite: string | null; prioridad: 'urgente' | 'alta' | 'media' | 'normal'; ruta: string;
  requiere_revision_humana: boolean; decision: string; puntos_a_confirmar: string[];
}
export interface Analisis {
  huella: string; version_reglas: string; aviso: string;
  entrada: { canal: string; canal_nombre: string; fecha_recepcion: string; caracteres: number; palabras: number };
  resumen: ResumenAnalisis; pasos: Paso[];
}

export interface FilaEvaluacion {
  id: string; titulo: string; aciertos: Record<string, boolean>;
  esperado: Record<string, unknown>; obtenido: Record<string, unknown>;
}
export interface ResultadoEvaluacion {
  total_casos: number; metricas: MetricasEvaluacion; campos: Record<string, Razon>; casos: FilaEvaluacion[]; nota: string; duracion_ms: number;
}
export interface Evaluacion {
  id: string; estado: 'pendiente' | 'completada' | 'error'; resultado: ResultadoEvaluacion | null; error: string | null;
  duracion_ms: number | null; creado_en: string; completado_en: string | null;
}

export interface ArchivoEntregable {
  ruta: string; nombre: string; tipo: string; criterio: string; detalle: string; bytes: number; sha256: string;
}
export interface Paquete {
  id: string; estado: 'pendiente' | 'completada' | 'error'; archivo: string | null; n_archivos: number | null; bytes: number | null;
  sha256: string | null; error: string | null; creado_en: string; completado_en: string | null;
}
export interface Entregables {
  archivos: ArchivoEntregable[]; total_bytes: number;
  entrega: (ArchivoEntregable & { contenido: { nombre: string; bytes: number }[]; leeme: string }) | null;
  ultimo_paquete: Paquete | null; recientes: Paquete[];
}
