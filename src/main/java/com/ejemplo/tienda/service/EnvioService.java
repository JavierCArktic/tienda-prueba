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
