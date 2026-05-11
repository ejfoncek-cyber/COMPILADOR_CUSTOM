import re

TIPO_ENTERO = r'\bRED\b'
TIPO_REAL = r'\bDEC\b'
TIPO_CADENA = r'\bPALABREO\b'
WHILE = r'\bwhile\b'
DO = r'\bdo\b'
FOR = r'\bfor\b'
IF = r'\bif\b'
ELSE = r'\belse\b'
RETURN = r'\breturn\b'
IDENTIFICADOR = r'\bjer[A-Z][a-z]+[0-9]{1,2}\b'
NUM_REAL = r'\b\d+\.\d+\b'
NUM_ENTERO = r'\b\d+\b'
CADENA = r'"[^"]*"'
OP_LOGICO = r'&&|\|\|'
OP_RELACIONAL = r'==|!=|>=|<=|>|<'
OP_ARITMETICO = r'[+\-*/%]'
ASIGNACION = r'='
MISCELANEOS = r'[(){},;]'

patrones = [
    (f'(?P<TIPO_ENTERO>{TIPO_ENTERO})'),
    (f'(?P<TIPO_REAL>{TIPO_REAL})'),
    (f'(?P<TIPO_CADENA>{TIPO_CADENA})'),
    (f'(?P<WHILE>{WHILE})'),
    (f'(?P<DO>{DO})'),
    (f'(?P<FOR>{FOR})'),
    (f'(?P<IF>{IF})'),
    (f'(?P<ELSE>{ELSE})'),
    (f'(?P<RETURN>{RETURN})'),
    (f'(?P<IDENTIFICADOR>{IDENTIFICADOR})'),
    (f'(?P<NUM_REAL>{NUM_REAL})'),
    (f'(?P<NUM_ENTERO>{NUM_ENTERO})'),
    (f'(?P<CADENA>{CADENA})'),
    (f'(?P<OP_LOGICO>{OP_LOGICO})'),
    (f'(?P<OP_RELACIONAL>{OP_RELACIONAL})'),
    (f'(?P<OP_ARITMETICO>{OP_ARITMETICO})'),
    (f'(?P<ASIGNACION>{ASIGNACION})'),
    (f'(?P<MISCELANEOS>{MISCELANEOS})'),
]

def tokenizar(codigo):
    patron_general = re.compile('|'.join(patrones))
    tokens = []
    renglon_actual = 1
    inicio_renglon = 0

    for match in patron_general.finditer(codigo):
        tipo = match.lastgroup
        lexema = match.group()
        
        inicio_match = match.start()
        renglones_previos = codigo.count('\n', inicio_renglon, inicio_match)
        if renglones_previos > 0:
            renglon_actual += renglones_previos
            inicio_renglon = codigo.rfind('\n', 0, inicio_match) + 1
            
        tokens.append({'tipo': tipo, 'lexema': lexema, 'renglon': renglon_actual})
        
    return tokens