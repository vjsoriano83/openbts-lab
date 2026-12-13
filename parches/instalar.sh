#!/bin/bash
# Instala el OpenBTS parcheado (compilado en ~/openbts-src) guardando el original.
# Uso: ssh -t openbts sudo /home/openbts/lab/parches/instalar.sh
set -e
[ "$(id -u)" -eq 0 ] || { echo "Ejecutar con sudo"; exit 1; }
A=/usr/local/src/openbts-2.6.0Mamou/apps
NUEVO=/home/openbts/openbts-src/openbts-2.6.0Mamou/apps/OpenBTS
[ -x "$NUEVO" ] || { echo "No encuentro el binario parcheado en $NUEVO"; exit 1; }

/home/openbts/lab/lab-stop.sh
[ -f $A/OpenBTS.fabrica ] || cp -p $A/OpenBTS $A/OpenBTS.fabrica
cp $NUEVO $A/OpenBTS
chmod 755 $A/OpenBTS

# El log del transceptor crecio a ~900 MB con la prueba en modo DEBUG: dejar las ultimas 20000 lineas
if [ -f $A/TRX26.log ] && [ $(stat -c %s $A/TRX26.log) -gt 100000000 ]; then
  tail -n 20000 $A/TRX26.log > $A/TRX26.log.tmp && mv $A/TRX26.log.tmp $A/TRX26.log
  echo "TRX26.log recortado"
fi

echo "Original: $(md5sum $A/OpenBTS.fabrica)"
echo "Instalado: $(md5sum $A/OpenBTS)"
echo "Listo. Arranca con: sudo /home/openbts/lab/lab-start.sh"
