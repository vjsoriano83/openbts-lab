# -*- coding: utf-8 -*-
# Parche 2 (laboratorio OpenBTS 2.6): SMS de bienvenida en cada registro que no sea periodico.
# OpenBTS 2.6 descartaba el "Location updating type" (GSM 04.08 10.5.3.5) y solo enviaba la
# bienvenida en IMSI attach segun SU tabla de TMSI. Ahora se guarda el tipo que indica el movil
# (0 normal, 1 periodico, 2 IMSI attach) y, si se define Control.LUR.WelcomeAlways, se envia
# la bienvenida en todo registro no periodico (encender el movil, salir del modo avion...).
# Uso (en la raiz del codigo): python p2_bienvenida.py

# --- Cabecera: guardar el tipo de registro ---
p = "GSM/GSML3MMMessages.h"
s = open(p).read()
if "updatingType" in s:
    print("p2: ya aplicado")
    raise SystemExit(0)
old = ("\tL3LocationAreaIdentity mLAI;\n\npublic:\n"
       "\tL3LocationUpdatingRequest():L3MMMessage() {}\n")
new = ("\tL3LocationAreaIdentity mLAI;\n"
       "\tunsigned mUpdatingType;\t// LAB: 0=normal 1=periodico 2=IMSI attach (04.08 10.5.3.5)\n\npublic:\n"
       "\tL3LocationUpdatingRequest():L3MMMessage(),mUpdatingType(0) {}\n\n"
       "\tunsigned updatingType() const { return mUpdatingType; }\n")
assert old in s
s = s.replace(old, new, 1)
open(p, "w").write(s)

# --- Implementacion: leer el tipo en lugar de saltarlo ---
p = "GSM/GSML3MMMessages.cpp"
s = open(p).read()
old = ("\t\t// skip updating type\n\t\trp += 4;\n"
       "\t\t// skip ciphering ket sequence number\n\t\trp += 4;\n")
# El octeto es CKSN (bits 8-5) + tipo (bits 4-1); readField lee primero los bits altos.
new = ("\t\t// LAB: primer semi-octeto = CKSN (bits 8-5), se ignora\n\t\trp += 4;\n"
       "\t\t// LAB: segundo semi-octeto = FOR (bit 4) + tipo de registro (bits 2-1)\n"
       "\t\tmUpdatingType = src.readField(rp,4) & 0x03;\n")
assert old in s
s = s.replace(old, new, 1)
old_t = "\tos << \"LAI=(\"<<mLAI<<\")\";"
new_t = "\tos << \"type=\" << mUpdatingType << \" \";\n\tos << \"LAI=(\"<<mLAI<<\")\";"
assert old_t in s
s = s.replace(old_t, new_t, 1)
open(p, "w").write(s)

# --- Controlador: cuando enviar la bienvenida ---
p = "Control/MobilityManagement.cpp"
s = open(p).read()
old = "\t// If this is an IMSI attach, send a welcome message.\n\tif (IMSIAttach) {\n"
new = ("\t// If this is an IMSI attach, send a welcome message.\n"
       "\t// LAB: con Control.LUR.WelcomeAlways, tambien en todo registro no periodico.\n"
       "\tbool welcomeAlways = gConfig.defines(\"Control.LUR.WelcomeAlways\") && (lur->updatingType()!=1);\n"
       "\tif (IMSIAttach || welcomeAlways) {\n")
assert old in s
s = s.replace(old, new, 1)
open(p, "w").write(s)
print("p2: aplicado (GSML3MMMessages.h/.cpp, MobilityManagement.cpp)")
