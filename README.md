# Una red GSM por dentro: laboratorio OpenBTS

![El servidor de 1U con los dos Samsung registrados en la red "VictorLab"](fotos/portada-1u-samsung.jpg)

Este repositorio acompaña a la serie de artículos **"Una red GSM por dentro"** que publico en
LinkedIn. En ella desmonto, pieza a pieza, una red 2G completa que cabe en un servidor de 1U:
estación base, central y base de datos de abonados.

El equipo es un OpenBTS@me de MicroEmbedded, montado en 2012. Lleva un mini-PC con Ubuntu 10.10,
una radio definida por software RAD-1 (derivada del USRP1, con reloj de referencia de 52 MHz),
OpenBTS 2.6 "Mamou" para la parte radio y Asterisk 1.6 como central. Lo compré a principios de
2022, hice unas pruebas y se quedó en un rincón hasta que el apagado del 2G me dio la excusa para
despertarlo.

El repositorio irá creciendo con la serie: cada episodio añadirá su material.

## Episodios

| Nº | Episodio | Material aquí |
|---|---|---|
| 0 | [Francia apagó el 2G. Yo acabo de encender uno en mi garaje](https://www.linkedin.com/pulse/francia-apag%C3%B3-el-2g-yo-acabo-de-encender-uno-en-mi-soriano-t%C3%A1rrega-uppde/) | [fotos](fotos/), [diagramas](img/), [parches](parches/) |
| 1 | [Tu número de teléfono no está en tu SIM](https://www.linkedin.com/pulse/tu-n%C3%BAmero-de-tel%C3%A9fono-est%C3%A1-en-sim-v%C3%ADctor-soriano-t%C3%A1rrega-0ekae/) | [captura del registro, guía de qué mirar e imágenes](episodios/ep01/) |

## Próximos episodios

La serie recorre la red elemento a elemento, siempre con lo que se ve en el equipo. El orden
puede cambiar según vayan las pruebas:

- 2 · La interfaz radio (I): la celda se anuncia
- 3 · La interfaz radio (II): canales, potencia y distancia
- 4 · La BTS: una radio definida por software
- 5 · Abis y la BSC: lo que OpenBTS se ahorra
- 6 · La MSC: el cerebro es una centralita
- 7 · HLR y VLR: la memoria de la red
- 8 · El SMSC: mensajes que esperan
- 9 · Dos centrales que se hablan: la interconexión con la centralita de casa
- 9 bis · El 112: cómo sabe la red adónde mandar una emergencia
- 10 · La tarjeta SIM
- 11 · Seguridad (I): lo que el 2G deja a la vista
- 12 · Seguridad (II): la estación base falsa
- 13 · Modernizar una BTS de 2012

## Para consultar

- [Glosario GSM](docs/glosario-gsm.md): los términos de la serie, cada uno con dónde se ve en
  el laboratorio.
- [El hardware](docs/hardware.md): qué hay dentro de la caja, por qué el reloj de 52 MHz y lo
  que aprendí rescatándola (la fuente, la ganancia, el límite de potencia).
- [La configuración de laboratorio, comentada](docs/configuracion-lab.md): los parámetros de
  OpenBTS que he tocado y para qué sirve cada uno.

## Qué hay

- [`parches/`](parches/): los cambios que hice al código de OpenBTS 2.6 y a `kal`. Corrigen el
  asterisco que llegaba a la red como dos puntos, envían el SMS de bienvenida en cada registro,
  permiten un remitente con nombre y pasan a la central la celda desde la que se llama.
- [`img/`](img/): diagramas de los artículos.
- [`fotos/`](fotos/): el equipo por fuera y por dentro, y los móviles en la red del laboratorio.
- [`docs/`](docs/): glosario, hardware y configuración.

## Privacidad

En las capturas y fotos están tapados los identificadores de las SIM y de los móviles (IMSI,
IMEI) y la dirección MAC del equipo. Las direcciones IP de mi red de casa aparecen
recortadas, con una etiqueta distinta para cada equipo: `192.168.X.XX` es el OpenBTS,
`192.168.X.XY` la centralita de casa (FreePBX) y `192.168.X.XZ` mi ordenador.

## Aviso legal

En España, como en casi todo el mundo, la banda de 900 MHz está adjudicada a los operadores y no
hay ningún canal libre: emitir en ella sin licencia no está permitido. Mi laboratorio emite a muy
baja potencia, dentro de un garaje, con una lista blanca que solo deja registrarse a mis dos SIM de
prueba y con las llamadas de emergencia bloqueadas en la propia celda. Si quieres reproducir algo
de esto, hazlo con cables y atenuadores o dentro de una jaula de Faraday, o con la autorización
correspondiente. Este material es divulgativo; no me hago responsable del uso que se haga de él.

## Licencia

Los parches modifican OpenBTS, que se distribuye con licencia AGPL v3, así que se publican con
esa misma licencia: texto completo en [`LICENSE`](LICENSE). El parche de `kal` sigue la licencia
de `kal`. Los textos, diagramas y fotos se publican con licencia CC BY 4.0: texto completo en
[`LICENSE-CC-BY-4.0.txt`](LICENSE-CC-BY-4.0.txt) y
[resumen en español](https://creativecommons.org/licenses/by/4.0/deed.es).

---

Víctor Soriano · ingeniero de telecomunicaciones · 📡 I speak engineer, I deliver as PM.
