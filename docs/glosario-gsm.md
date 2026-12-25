# Glosario GSM, con ejemplos del laboratorio

Parte de la serie ["Una red GSM por dentro"](../README.md).

La columna **En el laboratorio** dice dónde se ve cada término en mi OpenBTS 2.6 (consola,
log, configuración) o, si no existe, por qué. Los valores son reales, de diciembre de 2026.
Los identificadores de las SIM y de los móviles (IMSI, IMEI, ICCID) van tapados con `·`.

## 1. Identidades y números

| Término | Significado | En el laboratorio |
|---|---|---|
| **PLMN** | *Public Land Mobile Network*: una red móvil, identificada por MCC+MNC | La celda anuncia 460-07: el código de fábrica del equipo, que es el de China Mobile |
| **MCC** | *Mobile Country Code*, 3 cifras: país | `GSM.MCC 460` (China). España = 214. Pruebas = 001 |
| **MNC** | *Mobile Network Code*, 2-3 cifras: operador dentro del país | `GSM.MNC 07` (China Mobile). En España: 01 Vodafone, 03 Orange, 07 Movistar |
| **HPLMN / VPLMN** | Red de casa de la SIM / red visitada (roaming) | La HPLMN de las SIM de prueba es 460-07, por eso se enganchan solas |
| **FPLMN / EHPLMN** | Redes prohibidas guardadas en la SIM / redes equivalentes a la de casa | Ficheros de la SIM (se ven con pySim) |
| **IMSI** | *International Mobile Subscriber Identity*: identidad de la SIM = MCC + MNC + MSIN (hasta 15 cifras) | `460 07 ··········` (301). En `tmsis` y en el log |
| **MSIN** | *Mobile Subscriber Identification Number*: parte del IMSI tras MCC y MNC | 10 cifras (tapadas) |
| **TMSI** | *Temporary Mobile Subscriber Identity*: alias de 32 bits que asigna la red para no enviar el IMSI por el aire | `0x6b1b931a` en `tmsis`. Cambió al vaciar la tabla |
| **P-TMSI** | TMSI de la parte de datos (GPRS) | No aplica: OpenBTS 2.6 no tiene GPRS |
| **IMEI** | *International Mobile Equipment Identity*: identidad del terminal = TAC + SNR + dígito de control (15 cifras) | `35618004 ······ ·` (301), pedido con `QueryIMEI` |
| **TAC (en el IMEI)** | *Type Allocation Code*: 8 primeras cifras del IMEI, identifican el modelo | `35618004` (Samsung Galaxy Ace de prueba). No confundir con el TAC de 4G |
| **SNR / CD** | Número de serie (6 cifras) / dígito de control (algoritmo de Luhn) del IMEI | Tapados |
| **IMEISV** | IMEI + versión de software (16 cifras) | No se pide en esta configuración |
| **MSISDN** | El número de teléfono = CC + NDC + SN (formato E.164) | `301`, `302`: los asigna Asterisk en `extensions.conf` |
| **CC / NDC / SN** | Código de país (34 España) / código de red o zona / número de abonado | El laboratorio usa números cortos sin CC |
| **ICCID** | *Integrated Circuit Card ID*: número de serie de la tarjeta SIM (hasta 19-20 cifras, empieza por 89) | `8986 ···············`, grabado por el proveedor con pySim |
| **Ki** | Clave secreta de 128 bits de la SIM, compartida solo con el AuC | Aleatoria y no apuntada al grabar las SIM. OpenBTS 2.6 no la usa |
| **CHV1 / CHV2 (PIN / PIN2)** | *Card Holder Verification*: el PIN (CHV1) y el PIN2 (CHV2) del usuario; se desbloquean con PUK/PUK2 | Una tarjeta trae su PIN; en una "magic SIM" el PIN suele estar desactivado |
| **ADM** | Clave de administración de la tarjeta (*administrative*): autoriza **escribir** los ficheros protegidos (IMSI, ICCID, Ki, SPN…). La fija el fabricante/operador; tiene contador de intentos y, a diferencia del PIN, **sin PUK**: si se agota, la tarjeta queda bloqueada para escritura | Una tarjeta programable pide ADM para escribir IMSI/Ki; una "magic SIM" las deja escribir sin clave (por eso es insegura) |
| **Condiciones de acceso** | Nivel exigido para leer o escribir cada fichero de la SIM: ALW (siempre) < CHV1 (PIN) < CHV2 (PIN2) < ADM < NEV (nunca) | Con pySim, la escritura del EF.IMSI exige "nivel 11" (ADM) en una tarjeta programable |
| **MSRN** | *Mobile Station Roaming Number*: número temporal que el VLR da para encaminar una llamada entrante | No existe: todo está en una caja |
| **Location Number (LOCNO)** | Parámetro de la señalización entre centrales (ISUP/MAP) que identifica la zona geográfica del llamante. El MSC lo deriva de la celda (CGI) y se usa, entre otras cosas, para **encaminar el 112 al centro de emergencias (PSAP) que corresponde** | No existe en OpenBTS 2.6. Lo emulo en Asterisk: un parche pasa la celda en la cabecera SIP `P-Access-Network-Info` y el plan de marcación elige el LOCNO según el LAC |
| **Global Title (GT)** | Dirección SS7 de un elemento de red (HLR, MSC…) | No existe: OpenBTS no usa SS7 |

## 2. Celda y localización

| Término | Significado | En el laboratorio |
|---|---|---|
| **LA / LAC** | *Location Area* / *Location Area Code*: grupo de celdas; el móvil se registra al cambiar de LA | `GSM.LAC 1000` (0x3E8 en el log) |
| **LAI** | *Location Area Identity* = MCC + MNC + LAC | `LAI=(MCC=460 MNC=07 LAC=0x3e8)` en el log |
| **CI** | *Cell Identity*: número de celda dentro del LA | `GSM.CI 10` |
| **CGI** | *Cell Global Identity* = LAI + CI: identifica una celda en el mundo | 460-07-1000-10 |
| **BSIC** | *Base Station Identity Code* = NCC + BCC: distingue celdas vecinas en la misma frecuencia | NCC 0 + BCC 2 → BSIC 2 |
| **NCC / BCC** | *Network Colour Code* / *Base station Colour Code* | `GSM.NCC 0`, `GSM.BCC 2`. El BCC fija la secuencia de entrenamiento (`SETTSC 2`) |
| **Vecinas (BA list)** | Lista de frecuencias de celdas vecinas que el móvil debe medir (la celda la envía en el SI2 en reposo y en el SI5 durante una llamada) | `GSM.Neighbors 39 41 43` (no existen) |
| **RA / RAC** | *Routing Area*: equivalente del LA para datos (GPRS) | No aplica |
| **TA / TAC (en 4G)** | *Tracking Area* / *Tracking Area Code*: el "LAC" de LTE y 5G | No aplica (2G) |

## 3. Elementos de la red

| Término | Significado | En el laboratorio |
|---|---|---|
| **MS** | *Mobile Station* = ME (terminal) + SIM | Cada Samsung de prueba con su SIM |
| **ME / SIM / USIM** | Terminal / tarjeta 2G / tarjeta 3G-5G | Super SIM X-SIM (2G) |
| **BTS** | *Base Transceiver Station*: radio de la celda | RAD-1 + `transceiver` + capas bajas de OpenBTS |
| **BSC** | *Base Station Controller*: gestiona canales, potencia y traspasos de varias BTS | Dentro de OpenBTS |
| **BSS** | *Base Station Subsystem* = BTS + BSC | Todo OpenBTS |
| **TRAU / TC** | Transcodificador: convierte la voz GSM a 64 kbit/s (G.711) | Asterisk, si hiciera falta. Aquí no: los dos extremos usan GSM |
| **MSC** | *Mobile Switching Center*: la central; encamina llamadas, controla la movilidad | Asterisk (`extensions.conf`) + la parte de control de OpenBTS |
| **GMSC** | MSC pasarela hacia otras redes | El FreePBX de casa, enlazado por SIP, hace de pasarela hacia la red pública |
| **VLR** | *Visitor Location Register*: copia de los abonados presentes en la zona del MSC (con su TMSI y LAI) | Tabla TMSI de OpenBTS (`tmsis`, `TMSITable.txt`) + registro SIP de Asterisk |
| **HLR** | *Home Location Register*: base de datos maestra de abonados (IMSI, MSISDN, servicios y en qué VLR está; la zona concreta la lleva el VLR). Un operador puede tener varios | `sip.conf` y `extensions.conf` de Asterisk |
| **AuC** | *Authentication Center*: guarda el Ki y genera los tríos RAND/SRES/Kc | No existe en OpenBTS 2.6 |
| **EIR** | *Equipment Identity Register*: lista blanca/gris/negra de IMEI (terminales robados) | No existe |
| **SMSC** | *Short Message Service Center*: guarda y reenvía los SMS | `smqueue` |
| **NSS** | *Network Switching Subsystem* = MSC + VLR + HLR + AuC + EIR | Asterisk + OpenBTS |
| **OMC** | *Operation and Maintenance Center* | La consola `OpenBTS>` |
| **SGSN / GGSN / PCU** | Elementos de datos (GPRS) | No aplica |

## 4. Interfaces y protocolos

| Término | Significado | En el laboratorio |
|---|---|---|
| **Um** | Interfaz radio móvil-BTS | El aire, ARFCN 51 |
| **Abis** | BTS-BSC | Interna a OpenBTS (en Osmocom es real) |
| **A** | BSC-MSC (BSSAP sobre SS7) | Sustituida por SIP hacia Asterisk |
| **B…G (MAP)** | MSC-VLR (B), MSC-HLR (C), VLR-HLR (D), MSC-MSC (E), MSC-EIR (F), VLR-VLR (G) | No existen: todo en una caja |
| **SS7 / SCCP / MAP / ISUP** | Red de señalización de operadores / transporte / movilidad entre centrales / llamadas entre centrales | No existe; aquí todo es SIP |
| **LAPDm** | Capa 2 de la radio (adaptación de LAPD). Tramas SABM, UA, I, RR | `GSML2LAPDm.cpp` en el log |
| **SAPI 0 / 3** | Punto de acceso de capa 2: 0 = señalización, 3 = SMS | El SMS se envía por SAPI 3 (`LCH->send(ESTABLISH,3)`) |
| **RR / MM / CM** | Capa 3: *Radio Resource*, *Mobility Management*, *Connection Management* (CC llamadas, SS servicios, SMS) | `RadioResource.cpp`, `MobilityManagement.cpp`, `CallControl.cpp` |
| **CP / RP / TP** | Capas del SMS: *Connection*, *Relay*, *Transfer* | `CP-DATA`, `RP-DATA`, `TLDeliver` en el código |
| **SIP / RTP** | Señalización VoIP / voz en paquetes | OpenBTS (5062) ↔ Asterisk (5060), RTP desde 16484 |
| **GSMTAP** | Encapsulado para ver mensajes GSM en Wireshark | `GSMTAP.TargetIP` |

## 5. Radio

| Término | Significado | En el laboratorio |
|---|---|---|
| **ARFCN** | *Absolute Radio Frequency Channel Number* | 51 |
| **Bandas** | P-GSM 900 (ARFCN 1-124), E-GSM (975-1023), DCS 1800, PCS 1900, GSM 850 | `GSM.Band 900` |
| **Dúplex** | Subida (UL) y bajada (DL) separadas 45 MHz en GSM900 | 900,2 MHz (UL) / 945,2 MHz (DL) |
| **Portadora** | 200 kHz por canal | |
| **C0 / BCCH carrier** | Portadora que siempre emite y lleva los canales de control | La única portadora del laboratorio |
| **TDMA** | Reparto en el tiempo: 8 timeslots (TN0-TN7) por portadora | `chans`: voz en TN2 y TN3 |
| **Timeslot / burst** | 577 µs; una ráfaga de 156,25 bits | |
| **Trama TDMA** | 8 timeslots = 4,615 ms | El "reloj" del transceptor cuenta tramas |
| **Multitrama 26 / 51** | 26 tramas para tráfico (TCH+SACCH), 51 para control (BCCH/CCCH/SDCCH) | |
| **Supertrama / hipertrama** | 26×51 tramas / 2048 supertramas (≈3 h 28 min) | `frame 0:464395` en `uptime` |
| **FN** | *Frame Number* | Lo que avanza en `IND CLOCK` |
| **TSC** | *Training Sequence Code*: secuencia en el centro de cada ráfaga para ecualizar | `SETTSC 2` |
| **Tipos de ráfaga** | Normal, de acceso (RACH, más corta), de frecuencia (FCCH), de sincronización (SCH) | |
| **GMSK** | Modulación GSM; 270,833 ksímbolos/s (= 13 MHz / 48) | Por eso el reloj de 52 MHz |
| **TA** | *Timing Advance*: adelanto 0-63; cada paso ≈ 550 m de distancia | `TXTA` en `chans`; `delay` en el log |
| **RXLEV / RXQUAL / BER** | Nivel recibido / calidad / tasa de error | `DNLEV`, `DNBER` en `chans` |
| **RSSI** | Potencia recibida en la BTS | `RSSI` en `chans` y en el log |
| **Control de potencia** | La red ordena al móvil cuánto emitir (y la BTS ajusta la suya) | `TXPWR` en `chans`; `GSM.MS.Power.*` |
| **DTX / DRX** | Transmisión discontinua (silencios) / recepción discontinua (ahorro en reposo) | |
| **C1 / C2** | Criterios de selección y reselección de celda. El C2 añade desplazamientos y penalizaciones opcionales del SI3 | `GSM.CS.*`. Esta celda no emite los parámetros del C2 (Wireshark: `Selection Parameters: Not Present`), así que C2 = C1 |
| **Salto de frecuencia** | Cambio de portadora en cada trama | No: una sola portadora |
| **Handover** | Traspaso de una llamada a otra celda | No: una sola celda |

## 6. Canales lógicos

| Canal | Para qué | En el laboratorio |
|---|---|---|
| **FCCH** | *Frequency Correction*: tono puro para que el móvil se ajuste en frecuencia | TN0 (lo que busca `kal`) |
| **SCH** | *Synchronization*: número de trama y BSIC | TN0 |
| **BCCH** | *Broadcast Control*: System Information (identidad, parámetros de la celda) | TN0 |
| **PCH** | *Paging*: avisos al móvil cuando le llaman o le llega un SMS | `PagingResponseHandler` en el log |
| **RACH** | *Random Access* (subida): "quiero un canal" | `RACHL1Decoder received RA=…` |
| **AGCH** | *Access Grant*: asignación del canal (Immediate Assignment) | `AccessGrantResponder` |
| **CCCH** | PCH + RACH + AGCH | `GSM.CCD.CCCH_CONF` |
| **SDCCH** | *Stand-alone Dedicated Control*: registro, SMS, preparar llamadas | `SDCCH load: 0/12`; TN0 (4) y TN1 (8) |
| **SACCH** | *Slow Associated Control*: medidas y potencia, va con SDCCH o TCH | `SACCHL1Encoder` |
| **FACCH** | *Fast Associated Control*: roba tramas del TCH para señalizar en llamada | |
| **TCH/F, TCH/H** | Canal de tráfico (voz) completo / medio | `TCH/F` en `chans`, TN2-TN7 |
| **CBCH** | *Cell Broadcast* (mensajes de difusión) | No configurado |
| **Combinaciones** | I = TCH/F+FACCH+SACCH; V = FCCH+SCH+BCCH+CCCH+4 SDCCH; VII = 8 SDCCH | `SETSLOT 0 5`, `SETSLOT 1 7`, `SETSLOT 2..7 1` |

## 7. Procedimientos

| Término | Significado | En el laboratorio |
|---|---|---|
| **Selección / reselección de celda** | El móvil elige la mejor celda de una PLMN permitida | Selección manual de la red "OpenBTS" en los Samsung |
| **Location Update (LU)** | Registro: normal (cambio de LA), periódico (T3212) o IMSI attach (encendido) | `type=0/1/2` (gracias al parche 2) |
| **IMSI detach** | El móvil avisa de que se apaga | `IMSIDetachController` al activar el modo avión |
| **T3212** | Temporizador de registro periódico; en el aire va en unidades de 6 min | `GSM.T3212 12`: en OpenBTS el valor va en **minutos** → 12/6 = 2 en el SI3 (Wireshark: `T3212: 2`) → registro periódico cada **12 min** |
| **T3122** | Espera impuesta al móvil si la celda está congestionada | `load` en la consola |
| **Paging** | La red busca al móvil en su LA | `MTC … Q.931State=paging` |
| **Immediate Assignment** | Asignación de canal por el AGCH | `ChannelDescription=(… SDCCH/4-0 …)` |
| **Authentication / Ciphering Mode** | Desafío RAND/SRES con el Ki / orden de cifrar con A5 | No existen en OpenBTS 2.6 |
| **TMSI Reallocation** | Asignación de un TMSI nuevo | Tras `tmsis clear` |
| **Identity Request** | La red pide IMSI o IMEI | `MM Identity Response … IMEI=` |
| **CM Service Request** | El móvil pide un servicio: llamada (MOC), SMS, servicios suplementarios (SS) | `serviceType=MOC/SMS/SS` |
| **MOC / MTC** | Llamada originada / terminada en el móvil | `MOCController`, `MTCController` |
| **Setup → Call Proceeding → Alerting → Connect → Disconnect → Release** | Mensajes de una llamada (CC) | En el log de cada llamada |
| **MO-SMS / MT-SMS** | SMS enviado / recibido por el móvil | `serviceType=SMS`, `MTSMS` |
| **SS / USSD** | Servicios suplementarios / códigos `*#…#` | `service not supported` al marcar `1` |
| **A3 / A8 / A5 / COMP128** | Autenticación / generación de Kc / cifrado de la radio / algoritmo A3+A8 de las SIM antiguas | Clasificación de A5 en el *classmark* del log |
| **RAND / SRES / Kc** | Desafío / respuesta / clave de cifrado de sesión | No se usan |
| **Classmark** | Capacidades del móvil (potencia, cifrados soportados…) | `classmark=(… A5/1=0 A5/2=0 A5/3=1 powerCap=3 …)`: cifra con A5/1 (ese bit va invertido, 0 = disponible) y con A5/3, no con A5/2; clase de potencia 4 (2 W) |

## 8. Voz

| Término | Significado | En el laboratorio |
|---|---|---|
| **FR / HR / EFR / AMR** | Códecs GSM: *Full Rate* 13 kbit/s, *Half Rate*, *Enhanced Full Rate*, *Adaptive Multi-Rate* | Solo FR (`allow=gsm` en Asterisk) |
| **G.711** | 64 kbit/s, el de la telefonía fija | Lo usaría Asterisk hacia fuera |

## 9. Equivalencias con 4G/5G

| 2G (GSM) | 4G (LTE) | 5G |
|---|---|---|
| LAC / LAI | TAC / TAI | TAC / TAI |
| BTS + BSC | eNodeB | gNB |
| MSC / VLR | MME (+ IMS para la voz) | AMF (+ IMS) |
| HLR / AuC | HSS | UDM / AUSF |
| TMSI | GUTI (M-TMSI) | 5G-GUTI |
| IMSI | IMSI | SUPI (puede viajar cifrado, como SUCI, si el operador lo activa; solo en 5G SA) |
| A3/A8 (COMP128) | Milenage / TUAK | Milenage / TUAK |
| Solo la red autentica al móvil | Autenticación mutua (AKA) | AKA mejorada |
