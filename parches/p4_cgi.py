# -*- coding: utf-8 -*-
# Parche 4: OpenBTS envía la identidad de la celda en cada llamada saliente (MOC).
#
# Añade al SIP INVITE que OpenBTS manda a Asterisk la cabecera estándar de IMS
#   P-Access-Network-Info: 3GPP-GERAN; cgi-3gpp=<MCC><MNC><LAC hex 4><CI hex 4>
# (3GPP TS 24.229), p. ej. 3GPP-GERAN; cgi-3gpp=4600703E8000A para 460-07, LAC 1000, CI 10.
# Con ella la "MSC" (Asterisk) sabe desde qué celda se llama y puede encaminar una
# emergencia por zona (LOCNO), como hace una red real. Es la misma cabecera que usa el 4G (IMS)
# para encaminar el 112.
#
# Uso (en el equipo, como openbts): cd ~/openbts-src && python p4_cgi.py && cd openbts-2.6.0Mamou && make
import sys

F = "openbts-2.6.0Mamou/SIP/SIPEngine.cpp"
s = open(F).read()

if "P-Access-Network-Info" in s:
    print("p4 ya aplicado")
    sys.exit(0)

ins = """
	// LAB p4: identidad de la celda (CGI) para que la central pueda encaminar por zona (LOCNO).
	{
		char pani[96];
		snprintf(pani, sizeof(pani), "3GPP-GERAN; cgi-3gpp=%s%s%04lX%04lX",
			gConfig.getStr("GSM.MCC"), gConfig.getStr("GSM.MNC"),
			gConfig.getNum("GSM.LAC"), gConfig.getNum("GSM.CI"));
		osip_message_set_header(invite, "P-Access-Network-Info", pani);
		LOG(INFO) << "P-Access-Network-Info: " << pani;
	}
"""
# Insertar justo después de la llamada a sip_invite() de MOCSendINVITE (línea que termina en "mCSeq, mCodec);")
lines = s.split("\n")
idx = [i for i, l in enumerate(lines) if "mCallID.c_str(), mCSeq, mCodec);" in l]
if len(idx) != 1 or "sip_invite(" not in "\n".join(lines[idx[0]-3:idx[0]+1]):
    print("ERROR: no encuentro el punto de inserción en " + F)
    sys.exit(1)
lines.insert(idx[0] + 1, ins.rstrip("\n"))
s = "\n".join(lines)
open(F, "w").write(s)
print("p4 aplicado en " + F)
