package com.ejemplo.tienda.service;

import com.ejemplo.tienda.domain.LineaPedido;
import com.ejemplo.tienda.dto.PedidoDto;
import com.ejemplo.tienda.repository.MemoriaPedidoRepository;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class PedidoServiceTest {

    private final PedidoService servicio = new PedidoService(new MemoriaPedidoRepository());

    private static LineaPedido linea(int cantidad, String precio) {
        return new LineaPedido("libro", cantidad, new BigDecimal(precio));
    }

    @Test
    void sinDescuentoPorDebajoDelUmbral() {
        PedidoDto dto = servicio.crear("1", List.of(linea(2, "10.00")));
        assertEquals(new BigDecimal("20.00"), dto.total());
        assertEquals(2, dto.articulos());
    }

    @Test
    void aplicaDescuentoDesdeElUmbral() {
        PedidoDto dto = servicio.crear("2", List.of(linea(10, "10.00")));
        assertEquals(new BigDecimal("95.00"), dto.total());
    }

    @Test
    void recuperaUnPedidoGuardado() {
        servicio.crear("3", List.of(linea(1, "5.00")));
        assertTrue(servicio.buscar("3").isPresent());
        assertTrue(servicio.buscar("no-existe").isEmpty());
    }

    @Test
    void rechazaPedidosNoValidos() {
        assertThrows(IllegalArgumentException.class, () -> servicio.crear("4", List.of()));
        assertThrows(IllegalArgumentException.class, () -> linea(0, "1.00"));
        assertThrows(IllegalArgumentException.class, () -> linea(1, "-1.00"));
    }
}
