---
name: sdd-plan
description: Escribe el plan técnico de una especificación aprobada de OGR-Core3D (fase 3 del flujo SDD). Úsala cuando la especificación esté aprobada y se pida planificar o decidir cómo implementarla. Produce plan.md sin código.
argument-hint: "<NNN de la especificación>"
---

# Plan (cómo)

**Paso 0, dependencias.** Comprueba cada dependencia **dura**. Una especificación de este repositorio está hecha si está en `spec/completed/`. Si falta alguna, **para** y avisa. Si «Última reevaluación» está vacía, o algo de lo que depende ha cambiado después, pide pasar antes por `/sdd-clarify`. De las blandas que falten, el plan dice cómo se conectan cuando lleguen.

La especificación tiene que estar **aprobada**. Si no, para y dilo.

1. Lee `AGENTS.md`, `spec/constitution/`, la especificación y el código de las capas afectadas: `engine` (Rust), `core` (Python sin Qt) y `gui`.
2. Escribe `spec/features/<NNN>-*/plan.md` con la plantilla. **Sin código.** Cada apartado dice qué requisito cubre.
3. Cada decisión lleva la alternativa descartada y el porqué.
4. Respeta las capas de `tech-stack.md`, §3: el motor no sabe de Python fuera de su puerta, el núcleo no importa Qt y nada nombra a un programa.
5. Di qué cambia en **la lista de lo prometido** a los programas y qué tendrán que hacer ellos. Si no cambia nada, dilo también.
6. **Validación numérica**: la referencia externa de cada fórmula y la tolerancia. Sin referencia, márcalo como riesgo y pregunta. Lo que da un programa comercial es una comparación, no el valor esperado.
7. **Signos y unidades**: cita la fila de los convenios que aplica. Si falta una, se añade allí antes, con aprobación.
8. **Tiempo máximo**: cómo se mide y qué prueba lo vigila.
9. **Biblioteca nueva**: versión, licencia y por qué hace falta. No se instala sin el sí de la propietaria.
10. Pide aprobación. No escribas tareas ni código sin ella.
