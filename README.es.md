# OGR Core3D

**Lo que comparten los programas 3D de la suite [OpenGeoRock](https://opengeorock.org)**: el modelo
del terreno, los archivos, los resultados y la ventana.

[English version](README.md)

> **Estado: sin código.** La constitución está aprobada y lo siguiente es la primera especificación.

## Qué es y qué no es

No es un programa. Sobre él se harán cuatro, cada uno en su repositorio y con su instalador:

| Programa | Qué contesta |
|---|---|
| **OGR Slip3D** (el primero) | ¿Cuánta seguridad tiene un talud, y por dónde rompe? |
| **OGR MoveBlock** | ¿Hasta dónde llega una roca que cae, con cuánta energía y a qué altura? |
| **OGR Move** | Si se mueve, ¿hasta dónde llega y con qué fuerza? |
| **OGR FEM3D** | ¿Cuánto se mueve el terreno, y aguanta? |

| Aquí | En cada programa |
|---|---|
| El terreno como una lista ordenada de piezas, y qué hay en cada punto | Su método de cálculo |
| Leyes de resistencia, malla, sistemas de ecuaciones y filtración | Las leyes que solo usa él |
| El archivo del modelo, las órdenes, deshacer, importar y exportar, el informe | Sus órdenes propias |
| La ventana, la vista 3D y las tablas comunes | Sus diálogos y sus vistas de resultados |

Todo el cálculo se escribe en Rust; la ventana y los archivos, en Python con Qt.

## Dónde leer

- [Misión](spec/constitution/mission.md), [principios](spec/constitution/principles.md) y
  [tecnología](spec/constitution/tech-stack.md)
- [Convenios](spec/constitution/convenios.md): signos, componentes, unidades y ejes
- [Guía de interfaz](spec/constitution/guia-de-interfaz.md)
- [Hoja de ruta](spec/constitution/roadmap.md)
- [Por qué cinco repositorios, y qué lenguaje en cada capa](docs/decisiones/ADR-0001-cinco-repositorios-y-un-lenguaje-por-capa.md)

## Licencia

**GNU Affero General Public License v3.0 o posterior** (AGPL-3.0-or-later). El texto completo está en
[`LICENSE`](LICENSE).

- Se puede usar libremente, **también para trabajo profesional de ingeniería**, y cobrar ese trabajo
  sin pagar ni publicar nada.
- Quien lo **modifique** y deje usar su versión **a distancia, por una red**, tiene que ofrecer el
  código de esa versión.
- **No hay garantía de ningún tipo.** Los resultados se contrastan con cálculos independientes antes
  de basar nada en ellos. Un proyecto lo firma una persona, no un programa.

Las contribuciones se aceptan en los términos de [`CLA.md`](CLA.md); ver
[`CONTRIBUTING.md`](CONTRIBUTING.md) (en inglés).

© 2026 Samuel Sáez López.
