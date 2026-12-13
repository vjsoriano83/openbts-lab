# -*- coding: utf-8 -*-
# Parche 3 (laboratorio OpenBTS 2.6): remitente alfanumerico en los SMS generados por la BTS.
# OpenBTS 2.6 codificaba siempre la direccion de origen (TP-OA) en BCD. GSM 03.40 9.1.2.5
# permite tipo de numero "alfanumerico" (101b) con el texto en el alfabeto GSM de 7 bits
# empaquetado (03.38); el campo de longitud cuenta semi-octetos utiles. Si el remitente
# configurado contiene algo que no sea 0-9 * #, se envia como alfanumerico (max. 11 caracteres).
# Uso (en la raiz del codigo): python p3_remitente.py

# --- Cabecera ---
p = "SMS/SMSMessages.h"
s = open(p).read()
if "mAlpha" in s:
    print("p3: ya aplicado")
    raise SystemExit(0)
old = ("\tGSM::TypeOfNumber mType;\n\tGSM::NumberingPlan mPlan;\n\tGSM::L3BCDDigits mDigits;\n\npublic:\n\n"
       "\tTLAddress():TLElement() {}\n")
new = ("\tGSM::TypeOfNumber mType;\n\tGSM::NumberingPlan mPlan;\n\tGSM::L3BCDDigits mDigits;\n"
       "\tbool mAlpha;\t\t\t///< LAB: direccion alfanumerica (03.40 9.1.2.5)\n"
       "\tchar mText[12];\t\t\t///< LAB: texto del remitente alfanumerico (max. 11)\n\n"
       "\tvoid checkAlpha(const char* w);\n\npublic:\n\n"
       "\tTLAddress():TLElement(),mAlpha(false) { mText[0]='\\0'; }\n")
assert old in s
s = s.replace(old, new, 1)

old = ("\tTLAddress(GSM::TypeOfNumber wType, GSM::NumberingPlan wPlan, const char* wDigits)\n"
       "\t\t:TLElement(),\n\t\tmType(wType),mPlan(wPlan),mDigits(wDigits)\n\t{ }\n")
new = ("\tTLAddress(GSM::TypeOfNumber wType, GSM::NumberingPlan wPlan, const char* wDigits)\n"
       "\t\t:TLElement(),\n\t\tmType(wType),mPlan(wPlan),mDigits(wDigits)\n\t{ checkAlpha(wDigits); }\n")
assert old in s
s = s.replace(old, new, 1)

old = ("\tTLAddress(const char* wDigits)\n\t\t:TLElement(),\n"
       "\t\tmType(GSM::NationalNumber),mPlan(GSM::E164Plan),mDigits(wDigits)\n\t{ }\n")
new = ("\tTLAddress(const char* wDigits)\n\t\t:TLElement(),\n"
       "\t\tmType(GSM::NationalNumber),mPlan(GSM::E164Plan),mDigits(wDigits)\n\t{ checkAlpha(wDigits); }\n")
assert old in s
s = s.replace(old, new, 1)

old = ("\tconst char *digits() const { return mDigits.digits(); }\n")
new = ("\tconst char *digits() const { return mAlpha ? mText : mDigits.digits(); }\n")
assert old in s
s = s.replace(old, new, 1)

old = ("\tsize_t length() const { return 2 + mDigits.lengthV(); }\n")
new = ("\tsize_t length() const;\n")
assert old in s
s = s.replace(old, new, 1)
open(p, "w").write(s)

# --- Implementacion ---
p = "SMS/SMSMessages.cpp"
s = open(p).read()
old_w = ("void TLAddress::write(TLFrame& dest, size_t& wp) const\n{\n"
         "\tdest.writeField(wp,mDigits.size(),8);\n")
new_w = ("""// LAB: deteccion y codificacion de remitentes alfanumericos (GSM 03.40 9.1.2.5, 03.38)
void TLAddress::checkAlpha(const char* w)
{
	mAlpha = false;
	mText[0] = '\\0';
	if (!w) return;
	for (const char* c = w; *c; c++) {
		if (!((*c>='0' && *c<='9') || *c=='*' || *c=='#')) { mAlpha = true; break; }
	}
	if (!mAlpha) return;
	strncpy(mText, w, sizeof(mText)-1);
	mText[sizeof(mText)-1] = '\\0';
	mType = (GSM::TypeOfNumber)5;	// alfanumerico
	mPlan = (GSM::NumberingPlan)0;	// desconocido
}

// Caracter ASCII -> alfabeto GSM por defecto (03.38). Letras, cifras y la mayoria de signos
// coinciden; '@' es 0x00, '_' es 0x11, '$' es 0x02. Lo no representable se convierte en '?'.
static unsigned asciiToGSM7(char c)
{
	if (c=='@') return 0x00;
	if (c=='$') return 0x02;
	if (c=='_') return 0x11;
	if ((c>='A' && c<='Z') || (c>='a' && c<='z') || (c>='0' && c<='9')) return (unsigned)c;
	if (c==' ' || c=='!' || c=='"' || c=='#' || c=='%' || c=='&' || c=='\\'' || c=='(' || c==')' ||
	    c=='*' || c=='+' || c==',' || c=='-' || c=='.' || c=='/' || c==':' || c==';' || c=='<' ||
	    c=='=' || c=='>' || c=='?') return (unsigned)c;
	return (unsigned)'?';
}

size_t TLAddress::length() const
{
	if (!mAlpha) return 2 + mDigits.lengthV();
	size_t n = strlen(mText);
	return 2 + (n*7 + 7)/8;
}

void TLAddress::write(TLFrame& dest, size_t& wp) const
{
	if (mAlpha) {
		size_t n = strlen(mText);
		size_t octets = (n*7 + 7)/8;
		unsigned char packed[16];
		memset(packed, 0, sizeof(packed));
		// Empaquetado de septetos, el primero en los bits bajos del primer octeto.
		for (size_t i=0; i<n; i++) {
			unsigned v = asciiToGSM7(mText[i]) & 0x7f;
			size_t bit = i*7;
			packed[bit/8] |= (unsigned char)((v << (bit%8)) & 0xff);
			if ((bit%8) > 1) packed[bit/8 + 1] |= (unsigned char)(v >> (8 - bit%8));
		}
		// Longitud = semi-octetos utiles (03.40 9.1.2.5).
		dest.writeField(wp, (n*7 + 3)/4, 8);
		dest.writeField(wp, 0x01, 1);
		dest.writeField(wp, 5, 3);	// tipo: alfanumerico
		dest.writeField(wp, 0, 4);	// plan: desconocido
		for (size_t i=0; i<octets; i++) dest.writeField(wp, packed[i], 8);
		return;
	}
	dest.writeField(wp,mDigits.size(),8);
""")
assert old_w in s
s = s.replace(old_w, new_w, 1)

old_t = "\tos << \" digits=\" << mDigits;\n"
new_t = "\tif (mAlpha) os << \" text=\" << mText;\n\telse os << \" digits=\" << mDigits;\n"
assert old_t in s
s = s.replace(old_t, new_t, 1)
if "#include <string.h>" not in s and "#include <cstring>" not in s:
    s = "#include <string.h>\n" + s
open(p, "w").write(s)
print("p3: aplicado (SMS/SMSMessages.h/.cpp)")
