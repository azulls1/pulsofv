-- ════════════════════════════════════════════════════════════════════════════
-- Pulso FV · seguridad. Idempotente; toda migración que cree tablas debe terminar reaplicando este archivo.
-- 1) Rol propio de la aplicación (la contraseña se pasa con -v app_password=…)
-- 2) anon/authenticated no ven el esquema: se revocan esquema, tablas y secuencias; RLS forzado en todas las tablas.
-- 3) Una sola política por tabla, para pulsofv_app.
-- Uso: psql -v app_password="'…'" -f 002_seguridad.sql
-- ════════════════════════════════════════════════════════════════════════════
begin;

do $$
begin
    if not exists (select 1 from pg_roles where rolname = 'pulsofv_app') then
        create role pulsofv_app login;
    end if;
end $$;
alter role pulsofv_app with login password :app_password;
alter role pulsofv_app set search_path = pulsofv;

revoke all on schema pulsofv from public, anon, authenticated;
grant usage on schema pulsofv to pulsofv_app;
alter default privileges in schema pulsofv revoke all on tables from anon, authenticated;

do $$
declare
    t text;
    s text;
begin
    for t in select tablename from pg_tables where schemaname = 'pulsofv' loop
        execute format('revoke all on pulsofv.%I from public, anon, authenticated', t);
        execute format('alter table pulsofv.%I enable row level security', t);
        execute format('alter table pulsofv.%I force row level security', t);
        execute format('grant select, insert, update, delete on pulsofv.%I to pulsofv_app', t);
        execute format('drop policy if exists pulsofv_app_todo on pulsofv.%I', t);
        execute format('create policy pulsofv_app_todo on pulsofv.%I for all to pulsofv_app using (true) with check (true)', t);
    end loop;
    for s in select sequencename from pg_sequences where schemaname = 'pulsofv' loop
        execute format('revoke all on sequence pulsofv.%I from public, anon, authenticated', s);
        execute format('grant usage, select on sequence pulsofv.%I to pulsofv_app', s);
    end loop;
end $$;

commit;
