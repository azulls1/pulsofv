-- GENERADO por scripts/preparar_entregables.py — catálogo de entregables
begin;
delete from pulsofv.entregables;
insert into pulsofv.entregables (ruta, nombre, tipo, criterio, detalle, bytes, sha256, orden) values
    ('documento/Actividad1_Individual_HernandezMata_Adonai.docx', 'Documento de la actividad (Word)', 'Documento', 'Entrega', 'Propuesta de caso de uso completa · 10 páginas · Calibri 12 · interlineado 1,5', 268025, '7c47ee3fb16cb13309d28edc81f3459f2bf79a41da84f6f67bf3a3027efdad62', 0),
    ('documento/Actividad1_Individual_HernandezMata_Adonai.pdf', 'Documento de la actividad (PDF)', 'PDF', 'Entrega', 'El mismo documento en PDF, listo para leer y subir al campus', 425188, 'e83e0425eb25c86c72e21e5e03a3f321e70bd4daa178204814cbab450ad9ad86', 1),
    ('documento/Actividad1_Individual_HernandezMata_Adonai_Entrega.zip', 'Paquete de entrega', 'Paquete', 'Entrega', 'Documento .docx + .pdf y un LEEME que ubica cada criterio de la rúbrica', 674511, '5e329ee600974c0ebcd5b301e8692cf11e3d1f2ab39d42e9c25203abc873b400', 2),
    ('datos/casos_de_muestra.csv', 'Casos de muestra del simulador', 'Datos', 'Simulador', '12 reportes SINTÉTICOS con su etiqueta esperada (evento, caso válido, gravedad, duplicado)', 4666, '87f664c4c404f611ca6c572c66eb7b3b5c21b882bfc98f58ba0681ea0ca1f0e8', 3),
    ('figuras/arquitectura.png', 'Arquitectura de alto nivel (figura 1 del documento)', 'Figura', 'C4', 'Cuatro capas: canales, procesamiento con IA, decisión humana y gobierno', 226483, '553e0a03967f55a887ad34e591f591b92a51bb81835e53a67c87d9e23dca9168', 4),
    ('especificaciones/specs/001-pulso-fv/checklists/requisitos.md', 'requisitos.md', 'Especificación', 'Spec Kit', 'specs/001-pulso-fv/checklists', 5578, '0008aa653773f87bf041672c534f916e6c0af7a9445bcccbaae5b36d71fc4079', 5),
    ('especificaciones/specs/001-pulso-fv/contracts/api.md', 'api.md', 'Especificación', 'Spec Kit', 'specs/001-pulso-fv/contracts', 11935, '6785a5959e498aed4197fa52a978d3b13ba8399058d5a7fdca2d4df4e786de16', 6),
    ('especificaciones/specs/001-pulso-fv/data-model.md', 'data-model.md', 'Especificación', 'Spec Kit', 'specs/001-pulso-fv', 9803, '046be1a9e0ed821842a22c703c5f25272ea170d7e3193c3b00c3f42dc6b208b0', 7),
    ('especificaciones/specs/001-pulso-fv/plan.md', 'plan.md', 'Especificación', 'Spec Kit', 'specs/001-pulso-fv', 10471, '7f1a220d6b91fc96a6750cc97f67b329e3d91a6c206abf7106a5fb39434c363b', 8),
    ('especificaciones/specs/001-pulso-fv/quickstart.md', 'quickstart.md', 'Especificación', 'Spec Kit', 'specs/001-pulso-fv', 3484, 'd4c08010754d9c58e5b533a32476acbb3e4024a91d19f24a86e67dd4120558b3', 9),
    ('especificaciones/specs/001-pulso-fv/research.md', 'research.md', 'Especificación', 'Spec Kit', 'specs/001-pulso-fv', 9230, '94ad8f2205c1c35b93538ab6dde123c5b1f9bf83f251d9d87aeb3b0852bb3a7e', 10),
    ('especificaciones/specs/001-pulso-fv/spec.md', 'spec.md', 'Especificación', 'Spec Kit', 'specs/001-pulso-fv', 25250, 'c8f72db07e4813f87e7d9214a7c95ecba2b20390d955cd5994fdb1052ba21536', 11),
    ('especificaciones/specs/001-pulso-fv/tasks.md', 'tasks.md', 'Especificación', 'Spec Kit', 'specs/001-pulso-fv', 14897, 'df8823e6b0044acff7f576cb0341b6a209b93b3030566d71c1500fb0819e2558', 12),
    ('especificaciones/constitution.md', 'constitution.md', 'Especificación', 'Spec Kit', 'Principios del proyecto', 11814, 'c9d79ab19c72a8126f876ceaf6e7a155cfb72a9b219ac383fc0791d40c9fc659', 13),
    ('bmad/implementation-artifacts/sprint-status.yaml', 'sprint-status.yaml', 'BMad', 'BMad', 'implementation-artifacts', 2212, '5e693ab094576fb4cad12a94eec38162cd42f4c54d85e7b4315ef078f93a2a3d', 14),
    ('bmad/planning-artifacts/architecture.md', 'architecture.md', 'BMad', 'BMad', 'planning-artifacts', 11748, '21a51cf3d613081b6c1f1469a388959cb7fd5cd756f434eedad806bb5c3d00a0', 15),
    ('bmad/planning-artifacts/epics.md', 'epics.md', 'BMad', 'BMad', 'planning-artifacts', 12727, '85c0fa24314032009dea07785ca798d438cb8e5e614e86b52ce4906bfce88c00', 16),
    ('bmad/planning-artifacts/prd.md', 'prd.md', 'BMad', 'BMad', 'planning-artifacts', 6328, 'c5d25491456a19c73410b5fde841035cd4861732164695efb08c518e15b67278', 17),
    ('bmad/planning-artifacts/product-brief.md', 'product-brief.md', 'BMad', 'BMad', 'planning-artifacts', 7189, '7a8cd38c5551e8bf57af66b1f655f21edff97d283057b3076ad24a99bda1ead2', 18);
commit;
