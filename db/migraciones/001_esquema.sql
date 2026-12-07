-- ════════════════════════════════════════════════════════════════════════════
-- Pulso FV · simulador del flujo de farmacovigilancia — esquema pulsofv (Supabase maestría)
-- Esquema propio: todo vive en pulsofv.<tabla>; no se toca public.
-- Idempotente: se puede volver a correr sin perder datos.
-- ════════════════════════════════════════════════════════════════════════════
begin;

create schema if not exists pulsofv;

-- Contenido académico (una fila): textos de fuente/contenido.py, enunciado, parámetros y casos de muestra sintéticos.
create table if not exists pulsofv.contenido (
    id              text primary key check (id = 'actividad1'),
    datos           jsonb not null,
    actualizado_en  timestamptz not null default now()
);

-- Análisis hechos en el simulador: SOLO agregados anónimos (nunca el texto, ni IP, ni datos del visitante)
create table if not exists pulsofv.analisis (
    id                 uuid primary key default gen_random_uuid(),
    canal              text not null,
    veredicto          text not null check (veredicto in ('posible_evento', 'duda', 'sin_evento')),
    caso_valido        boolean not null,
    grave              boolean not null,
    posible_duplicado  boolean not null,
    prioridad          text not null,
    huella             text not null,
    creado_en          timestamptz not null default now()
);
create index if not exists analisis_creado on pulsofv.analisis (creado_en desc);

-- Evaluaciones en lote del simulador contra los casos de muestra (las ejecuta el worker de Celery)
create table if not exists pulsofv.evaluaciones (
    id             uuid primary key default gen_random_uuid(),
    task_id        text,
    estado         text not null default 'pendiente' check (estado in ('pendiente', 'completada', 'error')),
    resultado      jsonb,
    error          text,
    duracion_ms    int,
    creado_en      timestamptz not null default now(),
    completado_en  timestamptz
);
create index if not exists evaluaciones_creado on pulsofv.evaluaciones (creado_en desc);

-- Catálogo de archivos entregables (lo llena scripts/preparar_entregables.py en cada despliegue)
create table if not exists pulsofv.entregables (
    ruta      text primary key,
    nombre    text not null,
    tipo      text not null,
    criterio  text not null,
    detalle   text not null default '',
    bytes     bigint not null,
    sha256    text not null check (length(sha256) = 64),
    orden     smallint not null default 0
);

create table if not exists pulsofv.paquetes (
    id             uuid primary key default gen_random_uuid(),
    task_id        text,
    estado         text not null default 'pendiente' check (estado in ('pendiente', 'completada', 'error')),
    archivo        text,
    n_archivos     int,
    bytes          bigint,
    sha256         text,
    error          text,
    creado_en      timestamptz not null default now(),
    completado_en  timestamptz
);

-- Migra instalaciones que ya tenían más de un paquete pendiente.
lock table pulsofv.paquetes in share row exclusive mode;
with anteriores as (
    select id from pulsofv.paquetes
    where estado = 'pendiente'
    order by creado_en desc, id
    offset 1
)
update pulsofv.paquetes
set estado = 'error', error = 'Otro paquete tomó la reserva.', completado_en = now()
where id in (select id from anteriores);
create unique index if not exists paquetes_un_pendiente
    on pulsofv.paquetes ((true)) where estado = 'pendiente';

-- Las tablas quedan protegidas desde su creación, incluso si falla una migración posterior.
alter table pulsofv.contenido enable row level security;
alter table pulsofv.analisis enable row level security;
alter table pulsofv.evaluaciones enable row level security;
alter table pulsofv.entregables enable row level security;
alter table pulsofv.paquetes enable row level security;
revoke all on schema pulsofv from public, anon, authenticated;
revoke all on all tables in schema pulsofv from public, anon, authenticated;
do $$
begin
    if exists (select 1 from pg_roles where rolname = 'service_role') then
        revoke all on schema pulsofv from service_role;
        revoke all on all tables in schema pulsofv from service_role;
    end if;
end $$;

commit;
