# La configuración de laboratorio, comentada

Parte de la serie ["Una red GSM por dentro"](../README.md).

OpenBTS 2.6 lee un fichero `OpenBTS.config` con una línea por parámetro (`clave valor`). Estos
son los que he cambiado respecto al de fábrica, o los que más se ven en la serie, con lo que
hace cada uno. El resto se queda como viene en el ejemplo de OpenBTS.

Las IP de mi red de casa van recortadas (`192.168.X.XZ` es mi ordenador).

## Identidad de la celda

```
GSM.MCC 460
GSM.MNC 07
GSM.LAC 1000
GSM.CI 10
GSM.NCC 0
GSM.BCC 2
GSM.ShortName VictorLab
```

- **MCC/MNC 460-07** es el valor que traía el equipo y corresponde a China Mobile. Las SIM de
  prueba tienen esa misma red de casa, y por eso se registran solas. Un iPhone cercano ve la
  celda como "CHINA MOBILE": la celda se presenta con la identidad de un operador real. Cuando
  tenga SIM programables pasaré a 001-01, el código de pruebas.
- **LAC y CI** forman, con MCC y MNC, la identidad global de la celda (CGI). Cambiar el LAC
  obliga a los móviles a registrarse de nuevo.
- **NCC y BCC** forman el BSIC. El BCC fija además la secuencia de entrenamiento de las ráfagas.
- **ShortName** es el nombre que la red envía a los móviles ya registrados.

## Frecuencia y radio

```
GSM.Band 900
GSM.ARFCN 51
GSM.Neighbors 39 41 43
GSM.RxGain 70
GSM.PowerManager.MaxAttenDB 30
GSM.PowerManager.MinAttenDB 30
```

- **ARFCN 51** = 945,2 MHz de bajada y 900,2 MHz de subida. Es el valor de ejemplo de fábrica.
  En España toda la banda de 900 MHz está adjudicada: no hay canal libre.
- **Neighbors** son las vecinas que la celda anuncia. Aquí no existen, solo están para el
  ejemplo.
- **RxGain 70** (de fábrica, 47): con 47 la radio apenas oía a los móviles.
- **Atenuación fija en 30 dB**: la mínima potencia. Menos atenuación cuelga la radio o
  desensibiliza el receptor (detalles en [hardware](hardware.md)).

## Acceso y alcance

```
GSM.RACH.AC 1024
GSM.MS.TA.Max 5
GSM.CS.RXLEV_ACCESS_MIN 0
GSM.CS.MS_TXPWR_MAX_CCH 11
GSM.MS.Power.Max 33
```

- **RACH.AC 1024** bloquea las llamadas de emergencia en la celda. Ojo: el parámetro se lee
  en decimal. El comentario del fichero de fábrica dice `0x0400`, pero escrito así OpenBTS lo
  interpreta como 0 y deja las emergencias abiertas. Lo comprobé en Wireshark, en el System
  Information 3: con 1024 sale `ACC: 0x0400`.
- **TA.Max 5** limita el radio de la celda a unos 2,7 km (cada paso de timing advance son unos
  550 m). Los móviles a un metro llegan con 1-2 pasos de retraso: es retardo interno de la
  radio, no distancia. Con 0, la celda ignora sus peticiones de acceso.
- **RXLEV_ACCESS_MIN** es el nivel mínimo para usar la celda. Subido a 50 (−60 dBm), los
  móviles siguen mostrando barras pero no pueden llamar: tienen señal, pero no servicio.
- **MS_TXPWR_MAX_CCH 11** hace que los móviles pidan canal a 21 dBm. **MS.Power.Max 33**
  permite que suban a 33 dBm durante la llamada; el control de potencia los baja si no hace
  falta.

## Registro

```
#Control.OpenRegistration
Control.LUR.QueryIMEI 1
Control.LUR.WelcomeAlways 1
Control.NormalRegistrationWelcomeMessage Bienvenido al laboratorio GSM de Victor Soriano.
Control.NormalRegistrationWelcomeShortCode VictorLab
GSM.T3212 12
```

- **Registro cerrado**: solo entran las SIM dadas de alta en Asterisk.
- **QueryIMEI** hace que la red pida el IMEI en cada registro nuevo.
- **WelcomeAlways** es de mi [parche 2](../parches/): manda la bienvenida en todos los registros
  que no son periódicos. El remitente "VictorLab" con letras es el parche 3.
- **T3212 12**: registro periódico cada 12 minutos. En OpenBTS va en minutos, pero en el aire
  viaja en unidades de 6 minutos: Wireshark muestra `T3212: 2`.

## Para mirar con Wireshark

```
GSMTAP.TargetIP 192.168.X.XZ
```

OpenBTS manda una copia de los mensajes de radio a esa IP (puerto UDP 4729, formato GSMTAP).
Wireshark los decodifica directamente con el filtro `gsmtap`.

## Lo que se queda en casa

OpenBTS habla con Asterisk (5060), con `smqueue` (5063) y con la radio (5700-5702) por
`127.0.0.1`. En mi equipo esos puertos solo aceptan conexiones locales: un cortafuegos con
iptables cierra todo lo demás. La configuración de fábrica no lo hacía: los móviles estaban
dados de alta en Asterisk sin contraseña ni restricción de IP, así que cualquiera en la red
local podía hacerse pasar por uno de ellos.
