#!/bin/bash
# Vuelve al OpenBTS original de fabrica (deshace instalar.sh).
# Uso: ssh -t openbts sudo /home/openbts/lab/parches/volver-fabrica.sh
set -e
[ "$(id -u)" -eq 0 ] || { echo "Ejecutar con sudo"; exit 1; }
A=/usr/local/src/openbts-2.6.0Mamou/apps
[ -f $A/OpenBTS.fabrica ] || { echo "No hay copia de fabrica ($A/OpenBTS.fabrica)"; exit 1; }
/home/openbts/lab/lab-stop.sh
cp -p $A/OpenBTS.fabrica $A/OpenBTS
echo "Restaurado: $(md5sum $A/OpenBTS)"
