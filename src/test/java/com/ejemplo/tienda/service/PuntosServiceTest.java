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
