-- Aserciones antes de que corra 002. Incluye un caso que podría saltar RLS con BYPASSRLS.
do $$
begin
    if (select count(*) from pg_tables where schemaname = 'pulsofv') <> 5 or exists (
        select 1 from pg_tables where schemaname = 'pulsofv' and not rowsecurity
    ) then
        raise exception 'Las cinco tablas deben nacer con RLS';
    end if;
    if exists (
        select 1 from pg_tables as t cross join (values ('anon'), ('authenticated'), ('service_role')) as r(nombre)
        where t.schemaname = 'pulsofv' and
              (has_schema_privilege(r.nombre, 'pulsofv', 'USAGE') or
               has_table_privilege(r.nombre, format('pulsofv.%I', t.tablename), 'SELECT'))
    ) then
        raise exception 'El esquema deja leer antes de aplicar seguridad';
    end if;
end $$;

-- Simula privilegios heredados de una instalación previa.
create sequence pulsofv.prueba_secuencia;
grant all on schema pulsofv to service_role;
grant select, delete on all tables in schema pulsofv to service_role;
grant usage on sequence pulsofv.prueba_secuencia to service_role;
