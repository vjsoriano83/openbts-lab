# El hardware: una estación base en 1U

Parte de la serie ["Una red GSM por dentro"](../README.md).

![El equipo por dentro](../fotos/interior-1u.jpg)

El equipo es un OpenBTS@me de MicroEmbedded, montado hacia 2012 con la versión de comunidad
de OpenBTS (2.6 "Mamou"). Dentro de una caja de rack de 1U hay tres cosas: un mini-PC, una
radio definida por software y la fuente.

## Qué lleva dentro

- **Placa base:** Intel DN2800MT (Mini-ITX, Atom N2800). Solo toma 12 V por el conector P4 de
  4 pines; el ATX de 24 pines no va a la placa.
- **Sistema:** Ubuntu 10.10, que dejó de tener soporte en abril de 2012. No lo actualizo: el
  stack (GNU Radio 3.3, OpenBTS 2.6, Asterisk 1.6.2) depende de esas versiones exactas.
- **Radio:** RAD-1, una derivada del USRP1 de Ettus. Se conecta por USB 2.0 y el sistema la
  ve como un USRP1. Lleva un frontal de RF integrado con conectores separados de TX y RX.
- **Fuente:** Flex ATX de 1U y 200 W.

![La RAD-1](../fotos/interior-rad1.jpg)

## Por qué el reloj de 52 MHz

GSM transmite a 270,833 ksímbolos/s, que es exactamente 13 MHz / 48. El USRP1 de serie trae
un reloj de 64 MHz, que no es múltiplo de esa tasa, y hay que remuestrear. La RAD-1 lleva un
oscilador de 52 MHz (4 × 13 MHz), así que genera la tasa de símbolo exacta. Por eso OpenBTS usa
aquí el transceptor `Transceiver52M`.

## Cómo se reparte el trabajo

El PC hace casi todo. La FPGA de la radio solo mueve muestras entre la antena y el USB:

1. La RAD-1 convierte la señal de radio en muestras digitales (y al revés).
2. El proceso `transceiver` modula y demodula en el PC (GMSK, ráfagas, ecualizador) y habla con
   OpenBTS por UDP en `127.0.0.1`, puertos 5700-5702.
3. OpenBTS hace las capas GSM: canales, registro, llamadas y SMS.
4. Asterisk hace de central (MSC) y de base de datos de abonados (HLR). `smqueue` hace de
   centro de mensajes (SMSC).

## Lo que he aprendido rescatándolo

- **La fuente "muerta".** En diciembre de 2026 el equipo no arrancaba ni puenteando el PS_ON
  a masa. Compré una sustituta, pero la original acabó volviendo a la vida y es la que lleva.
  La sustituta se devolvió sin usar.
- **El disco, antes que nada.** Lo primero fue clonar el disco original con `dd` y trabajar
  siempre sobre la copia. El original se guarda como copia maestra.
- **Ganancia de recepción.** Con el valor de fábrica (`GSM.RxGain 47`), la radio solo oía
  señales muy cercanas. Con 70, los dos móviles se registraron a la primera.
- **El límite de potencia.** La potencia se controla con una atenuación: más dB, menos
  potencia. Medido con una escalera de 45 s por escalón: estable hasta 15 dB. A 10 dB el
  transceptor muere en 3 segundos y la radio se queda colgada hasta apagar el equipo. La
  sospecha es una caída de tensión de la RAD-1, que va alimentada por un empalme. Pendiente de
  medir con el polímetro.
- **Más potencia, menos alcance.** A 17 dB la señal de bajada mejora, pero el receptor se
  desensibiliza: el ruido sube de −46 a −39 dB FS y se pierde entre el 15 y el 22 % de las
  tramas de subida. La emisión fuerte se cuela en el propio receptor. Por eso uso 30 dB, la
  mínima potencia, que además es lo prudente.
- **Arranque en frío.** Emitiendo a mucha potencia, el arranque fallaba con
  `TRX is dead`. Con 30 dB arranca a la primera.

## Las antenas

![El equipo por detrás](../fotos/trasera-1u.jpg)

TX y RX van a conectores SMA separados. Con dos antenas pegadas, parte de lo que se emite
entra por la de recepción. Separarlas con alargadores es la mejora más barata que tengo
pendiente, antes que subir la potencia.

## Aviso

Emitir en 900 MHz sin licencia no está permitido en España. El laboratorio emite a la mínima
potencia, en un garaje, solo para mis dos móviles y con las emergencias bloqueadas en la celda.
Lo ideal para reproducirlo es cable con atenuadores o una jaula de Faraday.
