package com.ejemplo.tienda.repository;

import com.ejemplo.tienda.domain.Pedido;

import java.util.Optional;

public interface PedidoRepository {

    void guardar(Pedido pedido);

    Optional<Pedido> buscar(String id);
}
