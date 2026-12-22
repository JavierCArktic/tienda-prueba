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
