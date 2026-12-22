# Reglas del equipo

Las lee cualquier asistente de IA del IDE (GitHub Copilot, y Claude a través de `CLAUDE.md`).
Están escritas para este proyecto de prueba. En un proyecto real cambia la sección "Proyecto".

## Proyecto
- Gestor de pedidos de ejemplo. Java 21 y Maven, sin Spring y sin base de datos.
- Compilar y probar: `mvn -q verify`

## Arquitectura
- controller -> service -> repository. Nunca al revés ni saltando capas.
- La API expone DTO, no entidades.

## Nomenclatura
- Clases en PascalCase con sufijo de capa: `PedidoController`, `PedidoService`, `PedidoRepository`, `PedidoDto`.
- Métodos: verbo + objeto (`calcularTotal`). Booleanos: `es`, `tiene`, `puede`.
- Constantes en MAYUSCULAS_CON_GUION_BAJO. Paquetes en minúsculas.
- Código y comentarios en español.

## Reglas
- Inyección de dependencias por constructor.
- Sin `System.out` ni `printStackTrace`.
- Todo cambio de lógica lleva test.
- No añadas dependencias sin preguntar.
- No escribas secretos, datos de clientes ni URL internas en código, tests o ejemplos.
- No leas ni muestres archivos con claves (`.env`, `application-prod*`, certificados).
