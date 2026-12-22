package com.ejemplo.tienda.domain;

import java.util.List;

public record Pedido(String id, List<LineaPedido> lineas) {

    public Pedido {
        lineas = List.copyOf(lineas);
    }
}
