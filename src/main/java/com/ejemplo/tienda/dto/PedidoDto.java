package com.ejemplo.tienda.dto;

import java.math.BigDecimal;

public record PedidoDto(String id, int articulos, BigDecimal total) {
}
