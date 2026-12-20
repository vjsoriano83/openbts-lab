# Episodio 1 · El móvil y sus identidades

Material del episodio 1 de la serie ["Una red GSM por dentro"](../../README.md): [*Tu número de
teléfono no está en tu SIM*](https://www.linkedin.com/pulse/tu-n%C3%BAmero-de-tel%C3%A9fono-est%C3%A1-en-sim-v%C3%ADctor-soriano-t%C3%A1rrega-0ekae/), publicado el 20-dic-2026.

## Qué hay

- [`registro.pcap`](registro.pcap): captura de la interfaz radio de mi celda (formato GSMTAP), del
  11-dic-2026. Son 90 segundos y 813 tramas: dos móviles que se registran al quitar el modo avión,
  el SMS de bienvenida que reciben y una llamada al número de eco.
- [`registro-resumen.txt`](registro-resumen.txt): los 50 mensajes principales de esa captura, para
  leerla sin abrir Wireshark.
- [`ep01-identidades.png`](ep01-identidades.png) y [`ep01-registro.png`](ep01-registro.png): los
  diagramas del artículo.
- [`iphone-seleccion-red.png`](iphone-seleccion-red.png): la celda del laboratorio vista desde un
  iPhone ajeno, que la lista como "CHINA MOBILE".

## Cómo abrir la captura

Wireshark la decodifica sola: OpenBTS envía una copia de cada mensaje de radio por UDP al puerto
4729 y Wireshark reconoce ese formato. Filtros que ayudan:

- `gsm_a.dtap`: solo los mensajes entre el móvil y la red (quita la difusión de la celda).
- `gsm_a.dtap.msg_mm_type == 0x08`: las peticiones de registro (*Location Updating Request*).
- `gsm_a.dtap.msg_mm_type == 0x24`: el inicio de la llamada (*CM Service Request*).
- `gsm_sms`: los SMS de bienvenida.

## Qué mirar

| Trama | Segundo | Qué se ve |
|---|---|---|
| 29 | 6,23 | *Immediate Assignment*: la red le da un canal al móvil que lo ha pedido. |
| 34 | 6,54 | *Location Updating Request* del móvil negro. Se presenta con su alias (`TMSI 0x6b1b9319`), no con la IMSI. Tipo "IMSI attach" (acaba de encenderse), "No key is available" (esta red no autentica) y el Classmark 1: A5/1 disponible, clase de potencia 4. |
| 43 | 7,01 | *MM Information*: la red envía su nombre ("VictorLab") y la hora. |
| 48 | 7,24 | *Location Updating Accept*: registrado, 1 segundo después de recibir el canal. |
| 72 | 8,66 | El SMS de bienvenida, reensamblado de 5 fragmentos. El remitente es un nombre ("VictorLab"), no un número. |
| 83 | 9,27 | *Channel Release*: el móvil vuelve a reposo, 3 segundos después de empezar. |
| 122 | 14,07 | *Location Updating Request* del móvil blanco. No guardaba un alias válido (zona `0xFFFE`), así que se presenta con la IMSI en claro (aquí tapada). |
| 190 | 18,09 | *IMSI Detach Indication*: un móvil se despide de la red al apagarse o pasar a modo avión. |
| 614 | 72,21 | *CM Service Request*: empieza una llamada. Lleva el Classmark 2: A5/3 disponible, A5/2 no, banda E-GSM. |
| 624 | 72,68 | *Setup* al `*43`, el número de eco. Ese asterisco llega bien gracias al [parche 1](../../parches/). |

## Qué está tapado

La captura es la original salvo por esto:

- **IMSI.** Se conservan el país y la red (`460 07`) y las tres últimas cifras; las siete del medio
  van a cero: `460070000000681` (móvil blanco) y `460070000000280` (móvil negro). Están tapadas en
  los dos sitios donde viajan: la identidad del registro y el texto de los SMS de bienvenida.
- **Direcciones.** Las MAC y las IP de mi red de casa se han sustituido por direcciones de
  documentación: `192.0.2.1` es el OpenBTS y `192.0.2.2`, el ordenador que captura.
- **Metadatos.** El fichero se ha reescrito como pcap clásico, sin el nombre del interfaz ni los
  datos del equipo que capturó.

Los tiempos, los alias temporales (TMSI) y el resto de los mensajes están tal cual salieron por el
aire.

## Licencia

Captura, resumen e imágenes: CC BY 4.0 (ver [`LICENSE-CC-BY-4.0.txt`](../../LICENSE-CC-BY-4.0.txt)).
