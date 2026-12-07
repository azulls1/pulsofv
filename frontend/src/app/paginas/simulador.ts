import { Component, DestroyRef, computed, effect, inject, signal } from '@angular/core';
import { HttpClient, httpResource } from '@angular/common/http';
import { sinLanzar } from '../core/recursos';
import { Encabezado } from '../componentes/encabezado';
import { Figura } from '../componentes/figura';
import { Icono, NombreIcono } from '../componentes/icono';
import { Kpi } from '../componentes/kpi';
import { Revelar } from '../componentes/revelar';
import { ContenidoServicio } from '../core/contenido';
import { sinMovimiento } from '../core/movimiento';
import { Analisis, Caso, Evaluacion, EstadoItem, Evidencia, Paso, Razon } from '../core/modelos';

const NOMBRE_TRIAGE = { posible_evento: 'Posible reacción adversa', duda: 'Con duda: va a la bandeja', sin_evento: 'Sin evento' } as const;
const COLOR_PRIORIDAD = { urgente: 'bg-mal-suave text-mal', alta: 'bg-aviso-suave text-aviso', media: 'bg-acento-suave text-pine', normal: 'bg-acento-suave text-tenue' } as const;
const ICONO_ITEM: Record<EstadoItem, NombreIcono> = { ok: 'check', falta: 'x', alerta: 'alerta', info: 'flecha' };
const COLOR_ITEM: Record<EstadoItem, string> = { ok: 'text-bien', falta: 'text-mal', alerta: 'text-aviso', info: 'text-tenue' };
const NOMBRE_CAMPO: Record<string, string> = {
  evento: 'Evento', valido: 'Caso válido', grave: 'Grave', duplicado: 'Duplicado', edad: 'Edad', sexo: 'Sexo', farmacos: 'Fármacos', reacciones: 'Reacciones',
};

/**
 * Probar el flujo: el usuario pega o elige un reporte SINTÉTICO y el simulador (determinista y local, en el servidor)
 * recorre los pasos de la propuesta mostrando lo que haría la herramienta de mercado en cada uno.
 */
@Component({
  selector: 'app-simulador',
  imports: [Encabezado, Figura, Icono, Kpi, Revelar],
  template: `
    <app-encabezado titulo="Probar el flujo" icono="simulacion" etiqueta="Demostración del diseño · casos sintéticos">
      <span entrada>Elige un reporte de muestra o pega uno inventado y mira cada paso de la propuesta: qué datos se ocultan, si es un caso, qué entidades se
        extraen, si cumple los cuatro criterios mínimos, qué gravedad tiene, si es un posible duplicado, cuándo vence el plazo y por qué siempre decide una persona.</span>
    </app-encabezado>

    <div class="mb-6 flex gap-3 rounded-xl border border-aviso/40 bg-aviso-suave p-4 text-sm text-evergreen" role="note">
      <app-icono nombre="alerta" clase="mt-0.5 h-5 w-5 shrink-0 text-aviso" />
      <p><strong class="text-forest">Solo casos sintéticos.</strong> No pegues datos reales de pacientes ni de notificadores. La simulación corre en el servidor con reglas
        locales, sin servicios de IA ni llaves, y <strong class="text-forest">el texto no se guarda</strong>: solo queda un conteo anónimo del resultado.
        Es una demostración del diseño del documento, no un sistema de producción.</p>
    </div>

    <!-- Entrada -->
    <section class="grid gap-6 lg:grid-cols-[1fr_20rem]" aria-label="Reporte a analizar">
      <div class="panel grid gap-4">
        <h2 class="seccion !mb-0">1 · El reporte</h2>
        <label class="grid gap-1 text-sm text-evergreen">Casos de muestra (sintéticos)
          <select class="campo" [disabled]="cargando() || !casos().length" [value]="casoId() ?? ''" (change)="elegir($any($event.target).value)" aria-describedby="ayuda-caso">
            <option value="">Escribir o pegar uno propio…</option>
            @for (k of casos(); track k.id) { <option [value]="k.id">{{ k.id }} · {{ k.titulo }}</option> }
          </select>
        </label>
        @if (lista.isLoading()) {
          <p class="text-sm text-tenue" role="status">Cargando casos de muestra…</p>
        } @else if (lista.error()) {
          <div class="flex flex-wrap items-center gap-2 text-sm text-mal" role="alert">
            <span>No se pudieron cargar los casos de muestra.</span>
            <button type="button" class="boton" (click)="lista.reload()">Reintentar casos de muestra</button>
          </div>
        } @else if (!casos().length) {
          <div class="flex flex-wrap items-center gap-2 text-sm text-tenue" role="status">
            <span>Puedes escribir tu propio reporte sintético.</span>
            <button type="button" class="boton" (click)="lista.reload()">Volver a cargar casos</button>
          </div>
        }
        <label class="grid gap-1 text-sm text-evergreen">Texto de la comunicación
          <textarea class="campo min-h-44 resize-y font-sans leading-relaxed" rows="8" maxlength="4000" [value]="texto()"
                    (input)="editar($any($event.target).value)" placeholder="Pega aquí un reporte inventado de una sospecha de reacción adversa…"></textarea>
          <span class="flex justify-between font-mono text-micro text-tenue"><span id="ayuda-caso">Mínimo 10 caracteres</span><span>{{ texto().length }} / 4000</span></span>
        </label>
        <div class="grid gap-3 sm:grid-cols-2">
          <label class="grid gap-1 text-sm text-evergreen">Canal de entrada
            <select class="campo" [value]="canal()" (change)="canal.set($any($event.target).value); casoId.set(null)">
              @for (c of canales(); track c[0]) { <option [value]="c[0]">{{ c[1] }}</option> }
            </select>
          </label>
          <label class="grid gap-1 text-sm text-evergreen">Fecha de recepción (corre el plazo)
            <span class="campo-fecha">
              <input type="date" class="campo" [max]="hoy" [value]="fecha()" (change)="fecha.set($any($event.target).value); casoId.set(null)" />
            </span>
          </label>
        </div>
        <div class="flex flex-wrap items-center gap-3">
          <button type="button" class="boton" (click)="analizar()" [disabled]="cargando() || texto().trim().length < 10">
            <app-icono nombre="reproducir" clase="h-4 w-4" /> {{ cargando() ? (analisis() ? 'Actualizando…' : 'Analizando…') : 'Analizar' }}</button>
          @if (analisis()) {
            <button type="button" class="inline-flex items-center gap-1.5 rounded-lg border border-fog px-3 py-2 text-sm text-forest hover:border-forest" (click)="repetir()">
              <app-icono nombre="reiniciar" clase="h-4 w-4" /> Repetir animación</button>
          }
        </div>
        @if (cargando()) {
          <p class="sr-only" role="status">{{ analisis() ? 'Actualizando el análisis…' : 'Analizando el reporte…' }}</p>
        }
        @if (error()) { <p class="rounded-lg bg-mal-suave px-3 py-2 text-sm text-mal" role="alert">{{ error() }}</p> }
      </div>

      <aside class="panel grid content-start gap-3 text-sm text-evergreen" aria-label="Cómo leer el resultado">
        <h2 class="seccion !mb-0">Cómo leerlo</h2>
        <ul class="grid gap-2 text-xs leading-relaxed text-tenue">
          <li class="flex gap-2"><app-icono nombre="check" clase="h-4 w-4 shrink-0 text-bien" /> Dato encontrado, con su evidencia</li>
          <li class="flex gap-2"><app-icono nombre="x" clase="h-4 w-4 shrink-0 text-mal" /> Dato que falta: exige seguimiento</li>
          <li class="flex gap-2"><app-icono nombre="alerta" clase="h-4 w-4 shrink-0 text-aviso" /> Requiere atención del especialista</li>
          <li class="flex gap-2"><app-icono nombre="flecha" clase="h-4 w-4 shrink-0 text-tenue" /> Información</li>
        </ul>
        <p class="text-xs leading-relaxed text-tenue">Pulsa <strong class="text-forest">Ver evidencia</strong> junto a un dato para revisar el valor verificado o enmascarado.</p>
        @if (c.value(); as k) {
          <p class="rounded-lg bg-acento-suave p-3 font-mono text-etiqueta leading-relaxed text-pine">Plazo de demostración: {{ k.parametros['plazo_grave_dias'] }} días naturales
            para casos graves, contados desde la recepción. Es un parámetro: el documento solo dice «días naturales desde que la empresa conoce el caso».</p>
        }
      </aside>
    </section>

    <!-- Resultado -->
    @if (analisis(); as a) {
      <h2 class="seccion mt-10">2 · Resultado del análisis <span class="ml-2 font-mono normal-case tracking-normal text-tenue">huella {{ a.huella }}</span></h2>
      <section class="stagger-children grid grid-cols-2 gap-3 md:grid-cols-4 xl:grid-cols-7" aria-label="Resumen del caso" aria-live="polite">
        <div class="card-stat"><p class="card-stat__label">Triage</p><p class="font-display text-lectura font-semibold text-forest">{{ nombreTriage[a.resumen.veredicto_triage] }}</p><p class="card-stat__desc">puntaje {{ a.resumen.puntaje_triage.toFixed(2) }}</p></div>
        <div class="card-stat"><p class="card-stat__label">Caso</p>
          <p class="font-display text-lectura font-semibold" [class]="a.resumen.caso_valido ? 'text-bien' : 'text-mal'">{{ !a.resumen.hay_evento ? 'No aplica' : a.resumen.caso_valido ? 'Válido' : 'Incompleto' }}</p>
          <p class="card-stat__desc">{{ !a.resumen.hay_evento ? 'sin evento' : a.resumen.caso_valido ? '4 de 4 criterios' : 'faltan ' + a.resumen.criterios_faltantes.length }}</p></div>
        <div class="card-stat"><p class="card-stat__label">Gravedad</p>
          <p class="font-display text-lectura font-semibold" [class]="a.resumen.grave ? 'text-mal' : 'text-forest'">{{ !a.resumen.hay_evento ? 'No aplica' : a.resumen.grave ? 'Grave' : 'No grave' }}</p>
          <p class="card-stat__desc">{{ a.resumen.grave ? nombreNivel(a.resumen.nivel_gravedad) : 'con lo informado' }}</p></div>
        <div class="card-stat"><p class="card-stat__label">Duplicado</p>
          <p class="font-display text-lectura font-semibold" [class]="a.resumen.posible_duplicado ? 'text-aviso' : 'text-forest'">{{ a.resumen.posible_duplicado ? 'Posible' : 'No' }}</p>
          <p class="card-stat__desc">{{ !a.resumen.hay_evento ? 'sin evento' : 'frente a la base de muestra' }}</p></div>
        <div class="card-stat"><p class="card-stat__label">Plazo</p>
          <p class="font-display text-lectura font-semibold text-forest">{{ a.resumen.fecha_limite ?? 'Sin plazo' }}</p>
          <p class="card-stat__desc">{{ etiquetaPlazo(a.resumen.plazo_estado) }}</p></div>
        <div class="card-stat"><p class="card-stat__label">Prioridad</p>
          <p class="mt-1"><span class="etiqueta text-sm" [class]="colorPrioridad[a.resumen.prioridad]">{{ a.resumen.prioridad }}</span></p>
          <p class="card-stat__desc">{{ a.resumen.ruta === 'bandeja' ? 'en la bandeja' : 'muestreo de descartes' }}</p></div>
        <div class="card-stat border-aviso/50"><p class="card-stat__label">Revisión humana</p><p class="font-display text-lectura font-semibold text-aviso">Obligatoria</p><p class="card-stat__desc">decisión pendiente</p></div>
      </section>

      <div class="mt-6 grid items-start gap-6 xl:grid-cols-[1fr_24rem]">
        <ol class="grid gap-0" aria-label="Pasos del flujo">
          @for (p of pasosVisibles(); track p.id; let i = $index) {
            <li class="relative flex gap-4 pb-5 animate-fadeInUp">
              @if (i < a.pasos.length - 1) { <span class="absolute left-[1.05rem] top-9 -bottom-0 w-px bg-fog" aria-hidden="true"></span> }
              <span class="z-(--capa-elevado) flex h-9 w-9 shrink-0 items-center justify-center rounded-full font-mono text-etiqueta font-semibold" [class]="burbuja(p)">{{ p.numero }}</span>
              <article class="panel min-w-0 flex-1 !p-4" [class.opacity-70]="p.estado === 'omitido'">
                <header class="flex flex-wrap items-start justify-between gap-2">
                  <div class="min-w-0">
                    <h3 class="font-display text-lectura font-semibold leading-tight text-forest">{{ p.titulo }}</h3>
                    <p class="mt-0.5 text-sm text-evergreen">{{ p.resumen }}</p>
                  </div>
                  <span class="etiqueta max-w-full break-words bg-acento-suave font-mono text-micro text-pine" [title]="'Herramienta de mercado que propone el documento'">{{ p.herramienta }}</span>
                </header>
                @if (p.items.length) {
                  <ul class="mt-3 grid gap-1">
                    @for (it of p.items; track $index) {
                      <li class="grid grid-cols-[1.25rem_minmax(0,1fr)_auto] items-start gap-x-2 rounded-md px-1 py-1 text-sm hover:bg-acento-suave/60 sm:grid-cols-[1.25rem_9.5rem_minmax(0,1fr)_auto]"
                          [class.bg-acento-suave]="esResaltado(it.evidencia)">
                        <app-icono [nombre]="iconoItem[it.estado]" clase="mt-0.5 h-4 w-4 {{ colorItem[it.estado] }}" />
                        <span class="col-start-2 row-start-1 min-w-0 break-words leading-5 text-tenue"
                              [class]="p.id === 'duplicado' ? 'col-span-2 font-sans sm:col-span-3' : 'font-mono text-etiqueta'">{{ it.etiqueta }}</span>
                        <span class="col-span-2 col-start-2 row-start-2 min-w-0 break-words text-evergreen"
                              [class]="p.id === 'duplicado' ? 'sm:col-span-3' : 'sm:col-span-1 sm:col-start-3 sm:row-start-1'">{{ it.valor }}</span>
                        @if (it.evidencia; as evidencia) {
                          <button type="button" class="col-start-3 row-start-1 min-h-6 whitespace-nowrap rounded px-1.5 py-0.5 font-mono text-micro text-forest underline underline-offset-2 hover:bg-acento-suave sm:col-start-4"
                                  (click)="resaltar(evidencia)" [attr.aria-label]="'Ver evidencia de ' + it.etiqueta"
                                  [attr.aria-expanded]="esResaltado(evidencia)">Ver evidencia</button>
                          @if (esResaltado(evidencia)) {
                            <p class="col-span-2 col-start-2 row-start-3 mt-1 break-words text-xs text-evergreen sm:col-span-3 sm:row-start-2">{{ evidencia.texto }}</p>
                          }
                        }
                      </li>
                    }
                  </ul>
                }
                @for (n of p.notas; track $index) { <p class="mt-2 text-xs leading-relaxed text-tenue">{{ n }}</p> }
                @if (p.texto_documento) {
                  <details class="mt-3 text-xs text-tenue">
                    <summary class="min-h-6 cursor-pointer font-mono text-micro uppercase tracking-wider text-tenue">Lo que dice el documento (paso {{ p.fase }})</summary>
                    <p class="mt-1 border-l-2 border-fog pl-3 leading-relaxed">
                      @if (p.actor_documento) { <strong>{{ p.actor_documento }}</strong>&ngsp; }{{ p.texto_documento }}
                    </p>
                  </details>
                }
              </article>
            </li>
          }
        </ol>

        <aside class="panel grid content-start gap-3 xl:sticky xl:top-4" aria-label="Resumen de la revisión">
          <h2 class="seccion !mb-0">Resumen de la revisión</h2>
          <p class="text-xs text-tenue">Entrada por {{ a.entrada.canal_nombre.toLowerCase() }} el {{ a.entrada.fecha_recepcion }}.</p>
          @if (a.resumen.puntos_a_confirmar.length) {
            <div class="rounded-lg border border-aviso/40 bg-aviso-suave p-3">
              <p class="mb-1 font-mono text-micro uppercase tracking-wider text-aviso">Lo que el especialista debe confirmar</p>
              <ul class="grid gap-1 text-xs leading-relaxed text-evergreen">
                @for (q of a.resumen.puntos_a_confirmar; track $index) { <li class="flex gap-2"><span class="text-aviso">•</span>{{ q }}</li> }
              </ul>
            </div>
          }
        </aside>
      </div>
    }

    <!-- Gravedad y plazo a mano -->
    <h2 class="seccion mt-12">Gravedad y plazo, criterio por criterio</h2>
    <p class="mb-3 max-w-3xl text-sm text-tenue">Los pasos 4.3 y 4.5 del resultado, con interruptores: enciende los criterios, niégalos con «No» y mueve los días desde la recepción.</p>
    <app-figura carpeta="anatomia-gravedad" titulo="Tablero de gravedad y plazo: seis criterios, negación, aguja de prioridad y reloj del plazo" alto="76rem"
                pie="Figura interactiva · 1 a 6 alternan el criterio, Mayús + 1 a 6 el «No», y las flechas cambian los días" />

    <!-- Evaluación en lote -->
    <h2 class="seccion mt-12">3 · Medir el simulador con los casos de muestra</h2>
    <section class="card-hero !p-6 !text-left sm:!p-8" appRevelar>
      <div class="pointer-events-none absolute -right-16 -top-16 h-56 w-56 rounded-full bg-panel/5 blur-2xl orbe"></div>
      <div class="relative grid gap-6 md:grid-cols-[1fr_auto] md:items-center">
        <div>
          <p class="font-display text-xl font-semibold text-sobre-acento">Evaluar los 12 casos de muestra en lote</p>
          <p class="mt-1 max-w-2xl text-sm text-sobre-acento/70">Un worker de Celery pasa los casos sintéticos por el simulador y compara cada resultado con la etiqueta que se escribió al redactar el caso.
            Calcula los indicadores que propone el documento: sensibilidad del triage y exactitud por campo. Es una medición del simulador de demostración, no un resultado del piloto.</p>
        </div>
        <button type="button" (click)="evaluar()" [disabled]="evaluando()"
                class="inline-flex items-center justify-center gap-2 rounded-lg bg-panel px-5 py-2.5 text-sm font-medium text-forest transition hover:-translate-y-px disabled:opacity-60">
          <app-icono nombre="grafica" clase="h-4 w-4" /> {{ evaluando() ? 'Evaluando…' : 'Evaluar ahora' }}</button>
      </div>
      @if (errorEval()) { <p class="relative mt-4 rounded-lg bg-panel/10 px-3 py-2 text-sm text-mal-texto-claro" role="alert">{{ errorEval() }}</p> }
    </section>

    @if (evaluacion()?.resultado; as e) {
      <section class="stagger-children mt-6 grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6" aria-label="Métricas de la evaluación">
        <app-kpi etiqueta="Sensibilidad del triage" [valor]="razon(e.metricas.sensibilidad_triage)" [detalle]="fraccion(e.metricas.sensibilidad_triage) + ' casos con evento'" icono="diana" />
        <app-kpi etiqueta="Especificidad" [valor]="razon(e.metricas.especificidad_triage)" [detalle]="fraccion(e.metricas.especificidad_triage) + ' sin evento'" icono="filtro" />
        <app-kpi etiqueta="Criterios mínimos" [valor]="razon(e.metricas.criterios_minimos)" [detalle]="fraccion(e.metricas.criterios_minimos) + ' casos'" icono="usuarioCheck" />
        <app-kpi etiqueta="Gravedad" [valor]="razon(e.metricas.gravedad)" [detalle]="fraccion(e.metricas.gravedad) + ' casos'" icono="alerta" />
        <app-kpi etiqueta="Duplicados" [valor]="razon(e.metricas.duplicados)" [detalle]="fraccion(e.metricas.duplicados) + ' casos'" icono="enlace" />
        <app-kpi etiqueta="Exactitud por campo" [valor]="razon(e.metricas.exactitud_por_campo)" [detalle]="fraccion(e.metricas.exactitud_por_campo) + ' campos'" icono="checkCirculo" />
      </section>
      <section class="panel mt-4 overflow-x-auto !p-0" appRevelar>
        <table class="tabla min-w-[42rem]">
          <thead><tr><th>Caso</th>@for (k of campos; track k) { <th class="!text-center">{{ nombreCampo[k] }}</th> }</tr></thead>
          <tbody>
            @for (f of e.casos; track f.id) {
              <tr><td><span class="font-mono text-etiqueta text-tenue">{{ f.id }}</span>&ngsp;<span class="text-evergreen">{{ f.titulo }}</span></td>
                @for (k of campos; track k) {
                  <td class="text-center">
                    <app-icono [nombre]="f.aciertos[k] ? 'check' : 'x'" clase="mx-auto h-4 w-4 {{ f.aciertos[k] ? 'text-bien' : 'text-mal' }}" />
                    <span class="sr-only">{{ f.aciertos[k] ? 'Sí, acierto' : 'No, fallo' }}</span>
                  </td>
                }</tr>
            }
          </tbody>
        </table>
      </section>
      <p class="mt-2 text-xs text-tenue">{{ e.nota }} Los casos se redactaron junto con las reglas, por lo que acertar todos no demuestra desempeño con reportes reales.</p>
    }
  `,
})
export class SimuladorPagina {
  private readonly http = inject(HttpClient);
  protected readonly c = inject(ContenidoServicio).recurso;
  protected readonly lista = sinLanzar(httpResource<Caso[]>(() => '/api/casos'));
  private temporizador: ReturnType<typeof setTimeout> | undefined;
  private sondeo: ReturnType<typeof setTimeout> | undefined;

  protected readonly hoy = new Date().toLocaleDateString('en-CA');
  protected readonly casos = computed(() => this.lista.value() ?? []);
  protected readonly canales = computed(() => Object.entries(this.c.value()?.canales ?? { correo: 'Correo corporativo' }));
  protected readonly casoId = signal<string | null>(null);
  protected readonly texto = signal('');
  protected readonly canal = signal('correo');
  protected readonly fecha = signal(this.hoy);
  protected readonly cargando = signal(false);
  protected readonly error = signal('');
  protected readonly analisis = signal<Analisis | null>(null);
  protected readonly visibles = signal(0);
  protected readonly resaltado = signal<Evidencia | null>(null);
  protected readonly pasosVisibles = computed(() => (this.analisis()?.pasos ?? []).slice(0, this.visibles()));

  protected readonly evaluando = signal(false);
  protected readonly errorEval = signal('');
  protected readonly evaluacion = signal<Evaluacion | null>(null);

  protected readonly nombreTriage = NOMBRE_TRIAGE;
  protected readonly colorPrioridad = COLOR_PRIORIDAD;
  protected readonly iconoItem = ICONO_ITEM;
  protected readonly colorItem = COLOR_ITEM;
  protected readonly nombreCampo = NOMBRE_CAMPO;
  protected readonly campos = Object.keys(NOMBRE_CAMPO);

  constructor() {
    inject(DestroyRef).onDestroy(() => { clearTimeout(this.temporizador); clearTimeout(this.sondeo); });
    // Al recibir un análisis, los pasos aparecen uno por uno (todos de golpe con movimiento reducido)
    effect(() => { this.analisis(); this.revelar(); });
    // Última evaluación guardada, si la hay
    this.http.get<Evaluacion>('/api/evaluacion/ultima').subscribe({ next: (e) => this.evaluacion.set(e), error: () => undefined });
  }

  protected elegir(id: string) {
    const k = this.casos().find((x) => x.id === id);
    this.casoId.set(k?.id ?? null);
    if (!k) return;
    this.texto.set(k.texto);
    this.canal.set(k.canal);
    this.fecha.set(k.fecha_recepcion);
    this.analizar();
  }

  protected editar(valor: string) {
    this.texto.set(valor);
    this.casoId.set(null); // un texto editado ya no es el caso de muestra
  }

  protected analizar() {
    if (this.cargando() || this.texto().trim().length < 10) return;
    this.cargando.set(true);
    this.error.set('');
    this.resaltado.set(null);
    const cuerpo: Record<string, unknown> = { texto: this.texto().trim(), canal: this.canal() };
    if (this.fecha()) cuerpo['fecha_recepcion'] = this.fecha();
    if (this.casoId()) cuerpo['caso_id'] = this.casoId();
    this.http.post<Analisis>('/api/flujo/analizar', cuerpo).subscribe({
      next: (a) => { this.analisis.set(a); this.cargando.set(false); },
      error: (e) => {
        this.cargando.set(false);
        this.error.set(e?.status === 429 ? 'Demasiadas solicitudes seguidas: espera un momento e inténtalo de nuevo.'
          : e?.status === 422 ? (e?.error?.detail?.[0]?.msg ?? e?.error?.detail ?? 'Revisa el texto y la fecha.') : 'No se pudo analizar el reporte. Inténtalo de nuevo.');
      },
    });
  }

  protected repetir() {
    this.resaltado.set(null);
    this.revelar();
  }

  private revelar() {
    clearTimeout(this.temporizador);
    const total = this.analisis()?.pasos.length ?? 0;
    if (!total) { this.visibles.set(0); return; }
    if (sinMovimiento()) { this.visibles.set(total); return; }
    this.visibles.set(1);
    const paso = () => {
      if (this.visibles() >= total) return;
      this.visibles.update((n) => n + 1);
      this.temporizador = setTimeout(paso, 420);
    };
    this.temporizador = setTimeout(paso, 420);
  }

  protected resaltar(e: Evidencia) { this.resaltado.set(this.esResaltado(e) ? null : e); }
  protected esResaltado(e: Evidencia | null) { return !!e && e === this.resaltado(); }

  protected burbuja(p: Paso) {
    return { ok: 'bg-forest text-sobre-acento', alerta: 'bg-aviso text-sobre-acento', omitido: 'bg-acento-suave text-tenue', info: 'bg-acento-suave text-forest' }[p.estado];
  }
  protected nombreNivel(n: string) {
    return n === 'mortal_o_amenaza_vital' ? 'muerte o amenaza vital' : n === 'grave' ? 'criterio de gravedad' : '';
  }
  protected etiquetaPlazo(e: string) {
    return ({ en_plazo: 'en plazo', por_vencer: 'por vencer', vencido: 'vencido', sin_plazo_individual: 'sin plazo individual', no_aplica: 'no aplica' } as Record<string, string>)[e] ?? e;
  }

  // ── Evaluación en lote ──
  protected evaluar() {
    this.evaluando.set(true);
    this.errorEval.set('');
    this.http.post<{ id: string }>('/api/evaluacion', {}).subscribe({
      next: ({ id }) => this.sondear(id, Date.now()),
      error: (e) => {
        this.evaluando.set(false);
        this.errorEval.set(e?.status === 429 ? 'Demasiadas solicitudes seguidas: espera un minuto e inténtalo de nuevo.' : 'No se pudo encolar la evaluación.');
      },
    });
  }

  private sondear(id: string, inicio: number) {
    this.http.get<Evaluacion>(`/api/evaluacion/${id}`).subscribe({
      next: (e) => {
        if (e.estado === 'pendiente' && Date.now() - inicio < 60000) {
          this.sondeo = setTimeout(() => this.sondear(id, inicio), 700);
          return;
        }
        this.evaluando.set(false);
        if (e.estado === 'completada') this.evaluacion.set(e);
        else this.errorEval.set(e.error ?? 'La evaluación no terminó.');
      },
      error: () => { this.evaluando.set(false); this.errorEval.set('No se pudo leer el resultado de la evaluación.'); },
    });
  }

  protected fraccion(r: Razon) { return `${r.aciertos}/${r.total}`; }
  protected razon(r: Razon) { return r.razon == null ? '—' : `${Math.round(r.razon * 100)} %`; }
}
