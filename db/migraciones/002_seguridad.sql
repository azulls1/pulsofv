-- ════════════════════════════════════════════════════════════════════════════
-- Pulso FV · seguridad. Idempotente; toda migración que cree tablas debe terminar reaplicando este archivo.
-- 1) Rol propio de la aplicación (la contraseña se pasa con -v app_password=…)
-- 2) PUBLIC, anon, authenticated y service_role no ven el esquema, sus tablas ni sus secuencias.
-- 3) Una sola política por tabla, para pulsofv_app.
-- 4) Límites del rol para proteger los otros proyectos de la base compartida.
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
-- Dos procesos de API y dos del worker, con hasta cinco conexiones por proceso.
alter role pulsofv_app connection limit 25;
alter role pulsofv_app set statement_timeout = '15s';
alter role pulsofv_app set lock_timeout = '5s';
-- El worker mantiene la reserva de un ZIP durante su generación, hasta el límite duro de 60 s.
alter role pulsofv_app set idle_in_transaction_session_timeout = '75s';
alter role pulsofv_app nosuperuser nocreatedb nocreaterole noreplication nobypassrls;

revoke all on schema pulsofv from PUBLIC, anon, authenticated, pulsofv_app;
grant usage on schema pulsofv to pulsofv_app;
alter default privileges in schema pulsofv revoke all on tables from PUBLIC, anon, authenticated;
alter default privileges in schema pulsofv revoke all on sequences from PUBLIC, anon, authenticated;

do $$
declare
    t text;
    s text;
    hay_service_role boolean := exists (select 1 from pg_roles where rolname = 'service_role');
begin
    if hay_service_role then
        revoke all on schema pulsofv from service_role;
        alter default privileges in schema pulsofv revoke all on tables from service_role;
        alter default privileges in schema pulsofv revoke all on sequences from service_role;
    end if;
    for t in select tablename from pg_tables where schemaname = 'pulsofv' loop
        execute format('revoke all on pulsofv.%I from PUBLIC, anon, authenticated, pulsofv_app', t);
        if hay_service_role then
            execute format('revoke all on pulsofv.%I from service_role', t);
        end if;
        execute format('alter table pulsofv.%I enable row level security', t);
        execute format('alter table pulsofv.%I force row level security', t);
        if t in ('contenido', 'entregables') then
            execute format('grant select on pulsofv.%I to pulsofv_app', t);
        else
            execute format('grant select, insert, update, delete on pulsofv.%I to pulsofv_app', t);
        end if;
        execute format('drop policy if exists pulsofv_app_todo on pulsofv.%I', t);
        execute format('create policy pulsofv_app_todo on pulsofv.%I for all to pulsofv_app using (true) with check (true)', t);
    end loop;
    for s in select sequencename from pg_sequences where schemaname = 'pulsofv' loop
        execute format('revoke all on sequence pulsofv.%I from PUBLIC, anon, authenticated', s);
        if hay_service_role then
            execute format('revoke all on sequence pulsofv.%I from service_role', s);
        end if;
        execute format('grant usage, select on sequence pulsofv.%I to pulsofv_app', s);
    end loop;
end $$;

commit;
