# OGR Core3D

**Lo que comparten los programas 3D de la suite [OpenGeoRock](https://opengeorock.org)**: el modelo
del terreno, los archivos, los resultados y la ventana.

[English version](README.md)

> **Estado: hechos el esqueleto y el archivo del proyecto.** Se compila, se prueba y abre una ventana.
> Desde Python, un proyecto se crea, se cambia con órdenes, se comprueba, se guarda y se abre. Todavía
> no calcula nada.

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

## Cómo se compila

Las órdenes para prepararlo, compilarlo y probarlo están en [`AGENTS.md`](AGENTS.md). Pide Python 3.14 y
Rust 1.99. Está pensado para Windows 11 y para Linux de 64 bits con glibc 2.34 o posterior (Ubuntu
22.04, Debian 12). Por ahora se ha probado en Windows 11 y en Ubuntu 22.04.

Lo que puede usar un programa está en [`promised.toml`](core/ogr3d_core/promised.toml), y lo que cambia
de una versión a otra, en el [registro de cambios](CHANGELOG.md).

## Dónde leer

- [Misión](spec/constitution/mission.md), [principios](spec/constitution/principles.md) y
  [tecnología](spec/constitution/tech-stack.md)
- [Convenios](spec/constitution/convenios.md): signos, componentes, unidades y ejes
- [Guía de interfaz](spec/constitution/guia-de-interfaz.md)
- [Hoja de ruta](spec/constitution/roadmap.md)
- [Por qué cinco repositorios, y qué lenguaje en cada capa](docs/decisiones/ADR-0001-cinco-repositorios-y-un-lenguaje-por-capa.md)

## Licencia

**GNU Affero General Public License v3.0 o posterior** (AGPL-3.0-or-later). El texto completo está en
[`LICENSE`](LICENSE), y las obras de otros que usa, en [`THIRD_PARTY.md`](THIRD_PARTY.md) (en inglés).

- Se puede usar libremente, **también para trabajo profesional de ingeniería**, y cobrar ese trabajo
  sin pagar ni publicar nada.
- Quien lo **modifique** y deje usar su versión **a distancia, por una red**, tiene que ofrecer el
  código de esa versión.
- **No hay garantía de ningún tipo.** Los resultados se contrastan con cálculos independientes antes
  de basar nada en ellos. Un proyecto lo firma una persona, no un programa.

Las contribuciones se aceptan en los términos de [`CLA.md`](CLA.md); ver
[`CONTRIBUTING.md`](CONTRIBUTING.md) (en inglés).

© 2026 Samuel Sáez López.
