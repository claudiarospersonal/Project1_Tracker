# Seguimiento

## 25/12/2026

- Lenguaje elegido: MicroPython.
- Escritos el parpadeo del LED y el ping-pong (`src/`). Probados solo con un LoRa simulado; falta probarlos en las placas.
- El orden de los pines del LoRa está confirmado con la foto del reverso.
- 434,4 MHz se puede elegir según la ficha del DRF1278DM (error de 24 Hz).
- La orden del RSSI aparece en la guía del RF1276-868, no en la ficha del DRF1278DM. Sigue sin confirmar en este módulo.
- Los LoRa no se alimentan sin antena, ni siquiera para leer la configuración: una orden que no reconozcan podría salir por radio.

## 29/12/2026

- El código pasa al repositorio clonado, en la rama `prueba1` (sale de `main`).
- `main.py` es el único archivo que se ejecuta, desde el ordenador. Arriba se eligen la prueba (`blink` o `ping-pong`) y los puertos. Probado con placas simuladas.
- `main.py` solo llama a funciones: las del ordenador están en `pc/` y las de la placa en `src/`.
- Tests unitarios de todas las funciones importantes en `tests/`. Se ejecutan con `python -m pytest`.
- Primer ping-pong a 4 dBm (código 1), el nivel más bajo de la tabla de la ficha, porque los aparatos están cerca. Las antenas son cables de unos 17,3 cm.
