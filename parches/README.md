# Parches a OpenBTS 2.6 "Mamou" y a kal 0.3

OpenBTS es software libre, así que lo que no me gustaba lo podía cambiar. Cada parche es un
script de Python que modifica el código fuente en su sitio. Si detecta que ya está aplicado, no
hace nada.

| Parche | Ficheros | Qué arregla |
|---|---|---|
| `p1_bcd.py` | `GSM/GSML3CCElements.cpp` | Los dígitos BCD 0xA y 0xB se convertían en `:` y `;`. Ahora son `*` y `#` (GSM 04.08, 10.5.4.7), así que funcionan números como `*43`. |
| `p2_bienvenida.py` | `GSM/GSML3MMMessages.h/.cpp`, `Control/MobilityManagement.cpp` | Guarda el tipo de registro que indica el móvil (normal, periódico o IMSI attach). Con `Control.LUR.WelcomeAlways`, envía el SMS de bienvenida en todo registro no periódico. |
| `p3_remitente.py` | `SMS/SMSMessages.h/.cpp` | Remitente alfanumérico (GSM 03.40, 9.1.2.5, con el alfabeto de 7 bits de GSM 03.38) cuando el remitente configurado lleva letras (máximo 11). |
| `p4_cgi.py` | `SIP/SIPEngine.cpp` | Añade al SIP INVITE de las llamadas salientes la cabecera de IMS `P-Access-Network-Info: 3GPP-GERAN; cgi-3gpp=<MCC><MNC><LAC><CI>`, para que la central sepa desde qué celda se llama. |
| `kal-ganancia.patch` | `usrp_source.cc` de kal 0.3 | Permite fijar la ganancia de recepción con `-g` (antes era siempre el 70 % del rango). |

## Cómo se aplican

En el equipo, sobre una copia del código (nunca sobre el original):

```bash
cd ~/openbts-src/openbts-2.6.0Mamou
python ../p1_bcd.py && python ../p2_bienvenida.py && python ../p3_remitente.py
cd .. && python p4_cgi.py && cd openbts-2.6.0Mamou
make
```

Compila en unos segundos. `instalar.sh` copia el binario nuevo y guarda el original como
`apps/OpenBTS.fabrica`; `volver-fabrica.sh` lo restaura. Las rutas de los dos scripts son las de
mi equipo (`/usr/local/src/openbts-2.6.0Mamou` y `/home/openbts`): adáptalas al tuyo.
