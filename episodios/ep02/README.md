# Episodio 2 · La celda se anuncia

Material del episodio 2 de la serie ["Una red GSM por dentro"](../../README.md): *La configuración
dice lo que querías. El aire dice lo que hay*, que se publica el 27-dic-2026.

## Qué hay

- [`difusion-antes.pcap`](difusion-antes.pcap): 5 segundos de lo que mi celda emite sin que nadie
  se lo pida (formato GSMTAP), el 11-dic-2026 a las 07:40. Son 21 tramas con los cuatro mensajes
  System Information, capturados **antes** de corregir la configuración.
- [`difusion-despues.pcap`](difusion-despues.pcap): 13 minutos de esa misma difusión, el mismo día
  desde las 11:42, ya corregida. Son 3.267 tramas y recogen dos experimentos hechos en caliente: el
  cambio de la lista de vecinas y la subida del nivel mínimo de señal.
- [`difusion-resumen.txt`](difusion-resumen.txt): la rueda de mensajes, los cuatro mensajes tal
  como los decodifica Wireshark y la lista de cambios, para leerlo sin abrir la captura.
- Los diagramas del artículo: [`ep02-banda900.png`](ep02-banda900.png),
  [`ep02-multitrama51.png`](ep02-multitrama51.png), [`ep02-si3-wireshark.png`](ep02-si3-wireshark.png),
  [`ep02-si1-si4.png`](ep02-si1-si4.png) y [`ep02-c1.png`](ep02-c1.png).

## Cómo abrir las capturas

Wireshark las decodifica solas: OpenBTS envía una copia de cada mensaje de radio por UDP al puerto
4729 y Wireshark reconoce ese formato. Filtros que ayudan:

- `gsm_a.dtap.msg_rr_type == 0x1b`: solo el SI3. El SI1 es `0x19`, el SI2 `0x1a` y el SI4 `0x1c`.
- `gsm_a.rr.rxlev_access_min == 50`: los mensajes emitidos con el nivel mínimo subido a −60 dBm.
- Añade `gsmtap.frame_nr` como columna para ver el número de trama GSM de cada mensaje.

## Qué mirar

En `difusion-antes.pcap`:

| Trama | Segundo | Qué se ve |
|---|---|---|
| 1 a 9 | 0 a 1,88 | La rueda completa: SI2, SI3, SI4, SI1, SI2, SI3, SI4, SI3 y vuelta a empezar. Un mensaje cada 235 ms, que es lo que dura la multitrama de 51. El número de trama GSM de todos da resto 2 al dividirlo entre 51: es el hueco del canal de difusión (BCCH). |
| 2 | 0,24 | SI3 con `ACC: 0x0000`. La configuración decía "emergencias bloqueadas"; el aire decía que no. También `T3212: 2`: dos décimas de hora, 12 minutos. |
| 3 | 0,47 | SI4: un resumen del SI3. En sus *Rest Octets*, `Selection Parameters: Not Present`: la celda no emite los parámetros opcionales del criterio C2. |
| 4 | 0,74 | SI1: `List of ARFCNs = 0`. La lista de frecuencias de la celda dice canal 0, y la cabecera GSMTAP de esa misma trama dice que se emite en el 51. Solo importaría con salto de frecuencia, que esta celda no usa. |

En `difusion-despues.pcap`:

| Trama | Segundo | Qué se ve |
|---|---|---|
| 4 | 0,71 | SI3 con `ACC: 0x0400`: el bit 10 ya está activo. Va repetido en los cuatro mensajes (tramas 1 a 4). |
| 399 | 93,68 | SI2: la lista de vecinas pasa de `39 41 43` (los valores de fábrica, canales vacíos) a `108`, una celda real que la radio había visto al escanear la banda. |
| 1087 | 255,63 | SI2: vuelta a `39 41 43`. |
| 1510 | 355,20 | SI3: `RXLEV-ACCESS-MIN` pasa de 0 (−110 dBm) a 50 (−60 dBm). El SI4 lo repite en la trama 1513. Con ese valor en el aire, los móviles mostraban barras, pero no podían llamar. |
| 1886 | 443,70 | SI3: vuelta a 0. El SI4, en la trama 1889. |

Un detalle que no sale en ninguna trama concreta: los cambios se hicieron desde la consola de
OpenBTS sin reiniciar la celda. El número de trama avanza de 51 en 51 durante los 13 minutos, sin
un solo hueco.

Una advertencia sobre el bit 10: bloquea las emergencias a los móviles de las clases de acceso 0 a
9, que son los corrientes. La norma (TS 22.011, apartado 4.4) exime a las clases 11 a 15, y las SIM
de pruebas del laboratorio resultaron pertenecer a todas. El artículo lo cuenta.

## Qué está tapado

En la difusión de una celda no viaja la identidad de ningún abonado, así que aquí no hay IMSI ni
IMEI que tapar. Lo que se ha cambiado:

- **Direcciones.** Las MAC y las IP de mi red de casa se han sustituido por direcciones de
  documentación: `192.0.2.1` es el OpenBTS y `192.0.2.2`, el ordenador que captura.
- **Metadatos.** Los ficheros se han reescrito como pcap clásico, sin el nombre del interfaz ni los
  datos del equipo que capturó.
- **Solo la difusión.** `difusion-despues.pcap` lleva únicamente las tramas del canal de difusión
  (`gsmtap.chan_type == 1`) de dos capturas consecutivas, unidas y sin las tramas repetidas del
  tramo en que se solaparon. Las llamadas que había en esas capturas, con sus informes de medida,
  irán en la carpeta del episodio 3.

Los tiempos, los números de trama y el contenido de los mensajes están tal cual salieron por el
aire.

## Licencia

Capturas, resumen e imágenes: CC BY 4.0 (ver [`LICENSE-CC-BY-4.0.txt`](../../LICENSE-CC-BY-4.0.txt)).
