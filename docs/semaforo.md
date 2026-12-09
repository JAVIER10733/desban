# Semáforo

| Color    | Condición                                                                |
| -------- | ------------------------------------------------------------------------ |
| VERDE    | apelaciones_previas == 0 AND motivo identificable AND titularidad docs   |
| AMARILLO | todo lo demás                                                            |
| ROJO     | apelaciones_previas >= 2 OR (definitivo AND ya negado) OR historial >= 3 |

Precios: VERDE 1500¢ · AMARILLO 800¢ · ROJO 2000¢ (migración).
Reembolsos si pierde: VERDE 60% · AMARILLO 70% · ROJO 0%.
