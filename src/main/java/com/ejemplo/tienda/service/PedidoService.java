package com.ejemplo.tienda.service;

import com.ejemplo.tienda.domain.LineaPedido;
import com.ejemplo.tienda.domain.Pedido;
import com.ejemplo.tienda.dto.PedidoDto;
import com.ejemplo.tienda.repository.PedidoRepository;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.List;
import java.util.Optional;

public class PedidoService {

    private static final BigDecimal UMBRAL_DESCUENTO = new BigDecimal("100");
    private static final BigDecimal FACTOR_DESCUENTO = new BigDecimal("0.95");

    private final PedidoRepository repositorio;

    public PedidoService(PedidoRepository repositorio) {
        this.repositorio = repositorio;
    }

    public PedidoDto crear(String id, List<LineaPedido> lineas) {
        if (lineas.isEmpty()) {
            throw new IllegalArgumentException("Un pedido necesita al menos una línea");
        }
        Pedido pedido = new Pedido(id, lineas);
        repositorio.guardar(pedido);
        return aDto(pedido);
    }

    public Optional<PedidoDto> buscar(String id) {
        return repositorio.buscar(id).map(this::aDto);
    }

    private PedidoDto aDto(Pedido pedido) {
        BigDecimal total = pedido.lineas().stream()
                .map(LineaPedido::importe)
                .reduce(BigDecimal.ZERO, BigDecimal::add);
        if (total.compareTo(UMBRAL_DESCUENTO) >= 0) {
            total = total.multiply(FACTOR_DESCUENTO);
        }
        int articulos = pedido.lineas().stream().mapToInt(LineaPedido::cantidad).sum();
        return new PedidoDto(pedido.id(), articulos, total.setScale(2, RoundingMode.HALF_UP));
    }
}
