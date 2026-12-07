-- Escenario desechable. Supabase suele tener estos roles y privilegios por defecto.
create role anon nologin;
create role authenticated nologin;
create role service_role nologin bypassrls;
create schema pulsofv;
grant usage on schema pulsofv to PUBLIC, anon, authenticated, service_role;
alter default privileges in schema pulsofv grant select on tables to PUBLIC, anon, authenticated, service_role;

create schema ajeno;
create table ajeno.control (id integer);
grant usage on schema ajeno to service_role;
grant select on ajeno.control to service_role;
