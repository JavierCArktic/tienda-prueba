package com.ejemplo.tienda.repository;

import com.ejemplo.tienda.domain.Pedido;

import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

public class MemoriaPedidoRepository implements PedidoRepository {

    private final Map<String, Pedido> pedidos = new ConcurrentHashMap<>();

    @Override
    public void guardar(Pedido pedido) {
        pedidos.put(pedido.id(), pedido);
    }

    @Override
    public Optional<Pedido> buscar(String id) {
        return Optional.ofNullable(pedidos.get(id));
    }
}
