#!/usr/bin/env bash
# Pruebas progresivas de los controles. Cada una crea una rama, un cambio pequeño y su pull request.
#
#   bash scripts/pruebas.sh 1     # y luego 2, 3... en orden
#
# No usa ninguna IA. Solo necesita git y gh (GitHub CLI) con tu sesión.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

SERVICIO=src/main/java/com/ejemplo/tienda/service
CONTROLADOR=src/main/java/com/ejemplo/tienda/controller
TEST_SERVICIO=src/test/java/com/ejemplo/tienda/service
TEST_CONTROLADOR=src/test/java/com/ejemplo/tienda/controller

uso() {
  cat <<'TXT'
Uso: bash scripts/pruebas.sh NUMERO
  1  cambio correcto            (todo en verde)
  2  título sin ticket          (reglas en rojo)
  3  código sin test            (reglas y build en rojo)
  4  método mal nombrado        (build en rojo: Checkstyle)
  5  salto de capa              (build en rojo: ArchUnit)
  6  clave escrita en un archivo (secretos en rojo)
  7  pull request enorme        (reglas en rojo)
  8  subir directo a main       (GitHub debe rechazarlo)
TXT
}

preparar() {
  rama="prueba/$1"
  if [ -n "$(git status --porcelain)" ]; then
    echo "Tienes cambios sin guardar. Guárdalos o descártalos antes de seguir."; exit 1
  fi
  git switch -q main
  git pull -q --ff-only
  if git show-ref -q --verify "refs/heads/$rama" || git ls-remote --exit-code --heads origin "$rama" >/dev/null 2>&1; then
    echo "Ya ejecutaste esta prueba. Para repetirla, cierra su pull request y borra la rama:"
    echo "  gh pr close $rama --delete-branch"
    echo "  git branch -D $rama   (si sigue existiendo en tu copia)"
    exit 1
  fi
  git switch -q -c "$rama"
}

publicar() {
  titulo="$1"; esperado="$2"
  git add -A
  if git diff --cached --quiet; then
    echo "Ese cambio ya está integrado en main: no hay nada que probar."
    git switch -q main; git branch -q -d "$rama"; exit 0
  fi
  git commit -q -m "$titulo"
  git push -q -u origin "$rama"
  gh pr create --base main --head "$rama" --title "$titulo" --body "Prueba de los controles. Esperado: $esperado" \
    || echo "No he podido crear la pull request. Ábrela desde la web de GitHub: Pull requests > New > rama $rama, con el título: $titulo"
  git switch -q main
  echo
  echo "Abre el enlace de arriba. Cuando terminen los controles debes ver: $esperado"
}

case "${1:-}" in
1)
  preparar 1-correcta
  cat > $SERVICIO/EnvioService.java <<'JAVA'
package com.ejemplo.tienda.service;

import java.math.BigDecimal;

public class EnvioService {

    private static final BigDecimal GRATIS_DESDE = new BigDecimal("50");
    private static final BigDecimal COSTE = new BigDecimal("4.95");

    public BigDecimal costeDeEnvio(BigDecimal total) {
        if (total.compareTo(GRATIS_DESDE) >= 0) {
            return BigDecimal.ZERO;
        }
        return COSTE;
    }
}
JAVA
  cat > $TEST_SERVICIO/EnvioServiceTest.java <<'JAVA'
package com.ejemplo.tienda.service;

import org.junit.jupiter.api.Test;

import java.math.BigDecimal;

import static org.junit.jupiter.api.Assertions.assertEquals;

class EnvioServiceTest {

    private final EnvioService servicio = new EnvioService();

    @Test
    void cobraEnvioPorDebajoDeCincuenta() {
        assertEquals(new BigDecimal("4.95"), servicio.costeDeEnvio(new BigDecimal("49.99")));
    }

    @Test
    void envioGratisDesdeCincuenta() {
        assertEquals(BigDecimal.ZERO, servicio.costeDeEnvio(new BigDecimal("50")));
    }
}
JAVA
  publicar "TIE-2 calcula el coste de envio" "reglas, build y secretos en verde, y el botón de merge activo"
  ;;
2)
  preparar 2-sin-ticket
  cat > $SERVICIO/PuntosService.java <<'JAVA'
package com.ejemplo.tienda.service;

import java.math.BigDecimal;

public class PuntosService {

    public int puntosPorCompra(BigDecimal total) {
        return total.intValue() / 10;
    }
}
JAVA
  cat > $TEST_SERVICIO/PuntosServiceTest.java <<'JAVA'
package com.ejemplo.tienda.service;

import org.junit.jupiter.api.Test;

import java.math.BigDecimal;

import static org.junit.jupiter.api.Assertions.assertEquals;

class PuntosServiceTest {

    @Test
    void daUnPuntoPorCadaDiez() {
        assertEquals(4, new PuntosService().puntosPorCompra(new BigDecimal("47.00")));
    }
}
JAVA
  publicar "anade puntos por compra" "reglas en rojo (falta el ticket); build y secretos en verde"
  ;;
3)
  preparar 3-sin-test
  cat > $SERVICIO/RegaloService.java <<'JAVA'
package com.ejemplo.tienda.service;

public class RegaloService {

    public boolean mereceRegalo(int articulos) {
        return articulos >= 5;
    }
}
JAVA
  publicar "TIE-4 regalo a partir de cinco articulos" "reglas en rojo (sin test) y build en rojo (cobertura del código nuevo)"
  ;;
4)
  preparar 4-nombre
  cat > $SERVICIO/CuponService.java <<'JAVA'
package com.ejemplo.tienda.service;

import java.math.BigDecimal;

public class CuponService {

    public BigDecimal Aplicar_Cupon(BigDecimal total) {
        return total.subtract(BigDecimal.ONE);
    }
}
JAVA
  cat > $TEST_SERVICIO/CuponServiceTest.java <<'JAVA'
package com.ejemplo.tienda.service;

import org.junit.jupiter.api.Test;

import java.math.BigDecimal;

import static org.junit.jupiter.api.Assertions.assertEquals;

class CuponServiceTest {

    @Test
    void restaUnEuro() {
        assertEquals(BigDecimal.TEN, new CuponService().Aplicar_Cupon(new BigDecimal("11")));
    }
}
JAVA
  publicar "TIE-5 cupon de un euro" "build en rojo en el paso de nomenclatura; reglas y secretos en verde"
  ;;
5)
  preparar 5-salto-de-capa
  cat > $CONTROLADOR/AtajoController.java <<'JAVA'
package com.ejemplo.tienda.controller;

import com.ejemplo.tienda.repository.MemoriaPedidoRepository;

public class AtajoController {

    // Fallo a propósito: un controlador habla con el repositorio saltándose el servicio
    private final MemoriaPedidoRepository repositorio = new MemoriaPedidoRepository();

    public boolean existe(String id) {
        return repositorio.buscar(id).isPresent();
    }
}
JAVA
  cat > $TEST_CONTROLADOR/AtajoControllerTest.java <<'JAVA'
package com.ejemplo.tienda.controller;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;

class AtajoControllerTest {

    @Test
    void noExisteUnPedidoInventado() {
        assertFalse(new AtajoController().existe("x"));
    }
}
JAVA
  publicar "TIE-6 consulta rapida de pedidos" "build en rojo por ArchUnit (capas); reglas y secretos en verde"
  ;;
6)
  preparar 6-secreto
  mkdir -p src/main/resources
  # La clave es inventada y no abre nada. Se monta en dos trozos para que este script no la contenga entera.
  printf '# Clave inventada para probar el control\npagos.api-key=%s%s\n' 'Zx81Qm4Tf7Lp2Nc9' 'Vb5Hr3Ys6Dw0Kj8e' \
    > src/main/resources/application.properties
  publicar "TIE-7 configura la pasarela de pagos" "secretos en rojo; reglas y build en verde"
  ;;
7)
  preparar 7-enorme
  mkdir -p datos
  seq 1 700 > datos/lista.txt
  publicar "TIE-8 carga una lista de datos" "reglas en rojo (más de 600 líneas); build y secretos en verde"
  ;;
8)
  git switch -q main
  git pull -q --ff-only
  git commit -q --allow-empty -m "TIE-9 intento de subir directo a main"
  if git push -q origin main; then
    echo "MAL: GitHub ha aceptado el cambio. La rama main no está protegida (queda un commit vacío, sin consecuencias)."
  else
    echo "BIEN: GitHub lo ha rechazado. La puerta está cerrada."
    git reset -q --hard origin/main
  fi
  ;;
*)
  uso
  exit 1
  ;;
esac
