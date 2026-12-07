do $$
begin
    if exists (
        select 1 from pg_tables as t cross join (values ('anon'), ('authenticated'), ('service_role')) as r(nombre)
        where t.schemaname = 'pulsofv' and
              (has_schema_privilege(r.nombre, 'pulsofv', 'USAGE') or
               has_table_privilege(r.nombre, format('pulsofv.%I', t.tablename), 'SELECT, INSERT, UPDATE, DELETE'))
    ) or has_sequence_privilege('service_role', 'pulsofv.prueba_secuencia', 'USAGE') then
        raise exception 'Un rol público conservó permisos efectivos';
    end if;
    if not has_table_privilege('service_role', 'ajeno.control', 'SELECT') then
        raise exception 'Se modificaron permisos de otro esquema';
    end if;
    if (select count(*) from pg_class
        where relnamespace = 'pulsofv'::regnamespace and relkind = 'r' and relrowsecurity and relforcerowsecurity) <> 5
       or (select count(*) from pg_policies where schemaname = 'pulsofv' and roles = array['pulsofv_app']::name[]) <> 5 then
        raise exception 'RLS forzado y política exclusiva por tabla son obligatorios';
    end if;
    if not exists (
        select 1 from pg_roles where rolname = 'pulsofv_app' and rolconnlimit = 25
            and not rolsuper and not rolcreatedb and not rolcreaterole and not rolreplication and not rolbypassrls
            and rolconfig @> array['statement_timeout=15s', 'lock_timeout=5s', 'idle_in_transaction_session_timeout=75s']
    ) then
        raise exception 'Límites del rol de la aplicación incompletos';
    end if;
    if has_table_privilege('pulsofv_app', 'pulsofv.contenido', 'INSERT, UPDATE, DELETE')
       or has_table_privilege('pulsofv_app', 'pulsofv.entregables', 'INSERT, UPDATE, DELETE') then
        raise exception 'La aplicación debe consultar el contenido y el catálogo en modo de solo lectura';
    end if;
end $$;

set role pulsofv_app;
do $$
declare
    paquete uuid;
begin
    if (select count(*) from pulsofv.contenido where id = 'actividad1') <> 1
       or (select count(*) from pulsofv.entregables) < 1 then
        raise exception 'Faltan contenido o entregables, o el rol no los puede leer';
    end if;
    insert into pulsofv.paquetes default values
        on conflict ((true)) where estado = 'pendiente' do nothing returning id into paquete;
    if paquete is null then
        raise exception 'El rol de la aplicación no obtuvo la reserva';
    end if;
    insert into pulsofv.paquetes default values on conflict ((true)) where estado = 'pendiente' do nothing;
    if found then
        raise exception 'Se reservó dos veces un paquete pendiente';
    end if;
    update pulsofv.paquetes set estado = 'completada' where id = paquete;
end $$;
reset role;
