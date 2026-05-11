import csv

class TablaSimbolos:
    def __init__(self):
        self.simbolos = {}
        self.tipo_actual = None 

    def procesar_tokens(self, tokens):
        for token in tokens:
            tipo_token = token['tipo']
            lexema = token['lexema']

            if tipo_token == 'TIPO_ENTERO':
                self.tipo_actual = 'RED'
                self.simbolos[lexema] = '' 
            elif tipo_token == 'TIPO_REAL':
                self.tipo_actual = 'DEC'
                self.simbolos[lexema] = ''
            elif tipo_token == 'TIPO_CADENA':
                self.tipo_actual = 'PALABREO'
                self.simbolos[lexema] = ''
            elif lexema == ';':
                self.tipo_actual = None
                self.simbolos[lexema] = ''
            elif tipo_token == 'IDENTIFICADOR':
                if lexema not in self.simbolos:
                    if self.tipo_actual:
                        self.simbolos[lexema] = self.tipo_actual
                    else:
                        self.simbolos[lexema] = 'INDEFINIDO'
            elif tipo_token == 'NUM_ENTERO':
                self.simbolos[lexema] = 'RED'
            elif tipo_token == 'NUM_REAL':
                self.simbolos[lexema] = 'DEC'
            elif tipo_token == 'CADENA':
                self.simbolos[lexema] = 'PALABREO'
            else:
                if lexema not in self.simbolos:
                    self.simbolos[lexema] = ''

    def exportar_csv(self, nombre_archivo):
        with open(nombre_archivo, mode='w', newline='', encoding='utf-8') as archivo:
            writer = csv.writer(archivo) 
            writer.writerow(['Lexema', 'Tipo de Dato']) 
            for lexema, tipo in self.simbolos.items():
                writer.writerow([lexema, tipo])

    def imprimir_tabla_consola(self):
        if not self.simbolos:
            return
        ancho_lexema = max([len(str(lex)) for lex in self.simbolos.keys()] + [6])
        ancho_tipo = max([len(str(tip)) for tip in self.simbolos.values()] + [12])
        separador = f"+-{'-' * ancho_lexema}-+-{'-' * ancho_tipo}-+"
        print("\n" + separador)
        print(f"| {'Lexema'.ljust(ancho_lexema)} | {'Tipo de Dato'.ljust(ancho_tipo)} |")
        print(separador)
        for lexema, tipo in self.simbolos.items():
            print(f"| {str(lexema).ljust(ancho_lexema)} | {str(tipo).ljust(ancho_tipo)} |")
        print(separador)

class AnalizadorSemantico:
    def __init__(self, tabla_simbolos_diccionario):
        self.simbolos = tabla_simbolos_diccionario
        self.errores = []
        self.contador_errores = 1

    def registrar_error(self, lexema, renglon, descripcion):
        token_error = f"OJO{self.contador_errores}"
        self.errores.append([token_error, lexema, renglon, descripcion])
        self.contador_errores += 1

    def analizar(self, tokens):
        tipo_variable_izq = None
        esperando_asignacion = False
        estado_declaracion = False 
        variables_declaradas = set() 
        ultimo_tipo_visto = None 
        tipo_retorno_actual = None 

        for i, token in enumerate(tokens):
            lexema = token['lexema']
            tipo_token = token['tipo']
            renglon = token['renglon']
            
            if tipo_token in ['TIPO_ENTERO', 'TIPO_REAL', 'TIPO_CADENA']:
                estado_declaracion = True
                if i + 2 < len(tokens) and tokens[i+2]['lexema'] == '(':
                    if tipo_token == 'TIPO_ENTERO': tipo_retorno_actual = 'RED'
                    elif tipo_token == 'TIPO_REAL': tipo_retorno_actual = 'DEC'
                    elif tipo_token == 'TIPO_CADENA': tipo_retorno_actual = 'PALABREO'
                continue
                
            if lexema in [';', '(', '{']:
                estado_declaracion = False
                if lexema == ';':
                    tipo_variable_izq = None
                    esperando_asignacion = False

            if tipo_token == 'RETURN':
                esperando_asignacion = True
                tipo_variable_izq = tipo_retorno_actual
                continue

            if tipo_token == 'IDENTIFICADOR':
                tipo_dato = self.simbolos.get(lexema)
                ultimo_tipo_visto = tipo_dato

                if estado_declaracion:
                    if lexema in variables_declaradas:
                        self.registrar_error(lexema, renglon, f"Error: Duplicidad de variable/funcion '{lexema}'")
                    else:
                        variables_declaradas.add(lexema)
                else:
                    if lexema not in variables_declaradas:
                        if i + 1 < len(tokens) and tokens[i+1]['lexema'] == '(':
                            self.registrar_error(lexema, renglon, f"Error: Llamada a funcion '{lexema}' no declarada")
                        else:
                            self.registrar_error(lexema, renglon, f"Error: Variable '{lexema}' no declarada previamente")
                    
                    if not esperando_asignacion:
                        if i + 1 < len(tokens) and tokens[i+1]['lexema'] == '=':
                            tipo_variable_izq = tipo_dato
                            esperando_asignacion = True

            elif tipo_token in ['NUM_ENTERO', 'NUM_REAL', 'CADENA']:
                if tipo_token == 'NUM_ENTERO': ultimo_tipo_visto = 'RED'
                elif tipo_token == 'NUM_REAL': ultimo_tipo_visto = 'DEC'
                elif tipo_token == 'CADENA': ultimo_tipo_visto = 'PALABREO'

            elif tipo_token == 'OP_ARITMETICO':
                tipo_siguiente = None
                
                if i + 1 < len(tokens):
                    siguiente = tokens[i+1]
                    if siguiente['tipo'] == 'CADENA':
                        tipo_siguiente = 'PALABREO'
                    elif siguiente['tipo'] == 'IDENTIFICADOR':
                        tipo_siguiente = self.simbolos.get(siguiente['lexema'])

                if ultimo_tipo_visto == 'PALABREO' or tipo_siguiente == 'PALABREO':
                    if lexema in ['-', '*', '/', '%']:
                        self.registrar_error(lexema, renglon, f"Incompatibilidad aritmetica: el operador '{lexema}' no es valido con un PALABREO")
                
                if lexema == '/':
                    if esperando_asignacion and tipo_variable_izq == 'RED':
                        self.registrar_error(lexema, renglon, f"Incompatibilidad de tipos: la division '/' produce DEC, se requiere RED")
                    ultimo_tipo_visto = 'DEC'

            if esperando_asignacion and tipo_token in ['NUM_ENTERO', 'NUM_REAL', 'CADENA', 'IDENTIFICADOR']:
                tipo_derecha = ultimo_tipo_visto
                if tipo_derecha and tipo_derecha != 'INDEFINIDO':
                    if tipo_variable_izq == 'RED' and tipo_derecha != 'RED':
                        self.registrar_error(lexema, renglon, f"Incompatibilidad de asignación: se esperaba RED, se recibio {tipo_derecha}")
                    elif tipo_variable_izq == 'DEC' and tipo_derecha not in ['RED', 'DEC']:
                        self.registrar_error(lexema, renglon, f"Incompatibilidad de asignación: se esperaba DEC, se recibio {tipo_derecha}")
                    elif tipo_variable_izq == 'PALABREO' and tipo_derecha != 'PALABREO':
                        self.registrar_error(lexema, renglon, f"Incompatibilidad de asignación: se esperaba PALABREO, se recibio {tipo_derecha}")

    def exportar_csv(self, nombre_archivo):
        with open(nombre_archivo, mode='w', newline='', encoding='utf-8') as archivo:
            writer = csv.writer(archivo)
            writer.writerow(['Token', 'Lexema', 'Renglon', 'Descripcion'])
            for error in self.errores:
                writer.writerow(error)

    def imprimir_tabla_consola(self):
        if not self.errores:
            print("\n¡Análisis Semántico Limpio! No se detectaron errores.")
            return
        encabezados = ['Token', 'Lexema', 'Renglon', 'Descripcion']
        ancho_tok = max(len(encabezados[0]), max([len(str(e[0])) for e in self.errores]))
        ancho_lex = max(len(encabezados[1]), max([len(str(e[1])) for e in self.errores]))
        ancho_ren = max(len(encabezados[2]), max([len(str(e[2])) for e in self.errores]))
        ancho_des = max(len(encabezados[3]), max([len(str(e[3])) for e in self.errores]))
        separador = f"+-{'-'*ancho_tok}-+-{'-'*ancho_lex}-+-{'-'*ancho_ren}-+-{'-'*ancho_des}-+"
        print("\n" + separador)
        print(f"| {encabezados[0].ljust(ancho_tok)} | {encabezados[1].ljust(ancho_lex)} | {encabezados[2].ljust(ancho_ren)} | {encabezados[3].ljust(ancho_des)} |")
        print(separador)
        for e in self.errores:
            print(f"| {str(e[0]).ljust(ancho_tok)} | {str(e[1]).ljust(ancho_lex)} | {str(e[2]).ljust(ancho_ren)} | {str(e[3]).ljust(ancho_des)} |")
        print(separador)