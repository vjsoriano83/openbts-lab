# -*- coding: utf-8 -*-
# Parche 1 (laboratorio OpenBTS 2.6): conversion correcta de digitos BCD.
# OpenBTS convertia 0xA/0xB en ':' y ';' (d+'0'); deben ser '*' y '#'
# (GSM 04.08 10.5.4.7). Afecta a numeros marcados (CC Setup) y a los que se envian al movil.
# Uso (en la raiz del codigo): python p1_bcd.py
p = "GSM/GSML3CCElements.cpp"
s = open(p).read()
if "bcdToChar" in s:
    print("p1: ya aplicado")
    raise SystemExit(0)

helpers = """
// LAB (2026): digitos BCD segun GSM 04.08 10.5.4.7: 0xA='*', 0xB='#', 0xC-0xE='a'-'c'
static char bcdToChar(unsigned d)
{
	static const char table[] = "0123456789*#abc";
	return (d < 15) ? table[d] : '?';
}

static unsigned charToBcd(char c)
{
	switch (c) {
		case '*': return 0x0a;
		case '#': return 0x0b;
		case 'a': return 0x0c;
		case 'b': return 0x0d;
		case 'c': return 0x0e;
		default:  return ((unsigned)(c - '0')) & 0x0f;
	}
}

void L3BCDDigits::parse("""
assert s.count("\nvoid L3BCDDigits::parse(") == 1
s = s.replace("\nvoid L3BCDDigits::parse(", helpers, 1)

old_p = "\t\tmDigits[i++]=d1+'0';\n\t\tif (d2!=0x0f) mDigits[i++]=d2+'0';"
new_p = "\t\tmDigits[i++]=bcdToChar(d1);\n\t\tif (d2!=0x0f) mDigits[i++]=bcdToChar(d2);"
assert old_p in s
s = s.replace(old_p, new_p, 1)

old_w = ("\t\tif ((index+1) < numDigits) dest.writeField(wp,mDigits[index+1]-'0',4);\n"
         "\t\telse dest.writeField(wp,0x0f,4);\n"
         "\t\tdest.writeField(wp,mDigits[index]-'0',4);")
new_w = ("\t\tif ((index+1) < numDigits) dest.writeField(wp,charToBcd(mDigits[index+1]),4);\n"
         "\t\telse dest.writeField(wp,0x0f,4);\n"
         "\t\tdest.writeField(wp,charToBcd(mDigits[index]),4);")
assert old_w in s
s = s.replace(old_w, new_w, 1)

open(p, "w").write(s)
print("p1: aplicado en " + p)
