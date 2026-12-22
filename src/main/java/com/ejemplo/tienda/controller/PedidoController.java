package com.ejemplo.tienda.controller;

import com.ejemplo.tienda.domain.LineaPedido;
import com.ejemplo.tienda.dto.PedidoDto;
import com.ejemplo.tienda.service.PedidoService;

import java.util.List;

public class PedidoController {

    private final PedidoService servicio;

    public PedidoController(PedidoService servicio) {
        this.servicio = servicio;
    }

    public PedidoDto crear(String id, List<LineaPedido> lineas) {
        return servicio.crear(id, lineas);
    }

    public PedidoDto consultar(String id) {
        return servicio.buscar(id)
                .orElseThrow(() -> new IllegalArgumentException("No existe el pedido " + id));
    }
}
