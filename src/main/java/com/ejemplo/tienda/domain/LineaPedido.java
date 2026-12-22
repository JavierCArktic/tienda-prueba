package com.ejemplo.tienda.domain;

import java.math.BigDecimal;

public record LineaPedido(String producto, int cantidad, BigDecimal precio) {

    public LineaPedido {
        if (cantidad <= 0) {
            throw new IllegalArgumentException("La cantidad debe ser positiva");
        }
        if (precio.signum() < 0) {
            throw new IllegalArgumentException("El precio no puede ser negativo");
        }
    }

    public BigDecimal importe() {
        return precio.multiply(BigDecimal.valueOf(cantidad));
    }
}
