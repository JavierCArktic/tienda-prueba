package com.ejemplo.tienda.controller;

import com.ejemplo.tienda.domain.LineaPedido;
import com.ejemplo.tienda.repository.MemoriaPedidoRepository;
import com.ejemplo.tienda.service.PedidoService;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class PedidoControllerTest {

    private final PedidoController controlador =
            new PedidoController(new PedidoService(new MemoriaPedidoRepository()));

    @Test
    void creaYConsulta() {
        controlador.crear("1", List.of(new LineaPedido("libro", 1, new BigDecimal("12.50"))));
        assertEquals(new BigDecimal("12.50"), controlador.consultar("1").total());
    }

    @Test
    void avisaSiElPedidoNoExiste() {
        assertThrows(IllegalArgumentException.class, () -> controlador.consultar("x"));
    }
}
