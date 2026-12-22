package com.ejemplo.tienda.service;

import java.math.BigDecimal;

public class PuntosService {

    public int puntosPorCompra(BigDecimal total) {
        return total.intValue() / 10;
    }
}
