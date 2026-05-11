import csv

class GeneradorTriplos:
    def __init__(self):
        self.triplos = []
        self.contador_temp = 1
        self.linea_actual = 1
        self.funciones = {}
        self.ret_jmps = []
        self.lineas_eliminadas = set()

    def nueva_temporal(self):
        temp = f"T{self.contador_temp}"
        self.contador_temp += 1
        return temp

    def agregar_triplo(self, dato_objeto, dato_fuente, operador):
        self.triplos.append([self.linea_actual, dato_objeto, dato_fuente, operador])
        self.linea_actual += 1
        return len(self.triplos) - 1

    def infijo_a_posfijo(self, expresion):
        salida = []
        pila_operadores = []
        precedencia = {
            '*': 5, '/': 5, '%': 5,
            '+': 4, '-': 4,
            '>': 3, '<': 3, '>=': 3, '<=': 3, '==': 3, '!=': 3,
            '&&': 2, '||': 1
        }

        for token in expresion:
            lexema = token['lexema']
            tipo = token['tipo']

            if tipo in ['IDENTIFICADOR', 'NUM_ENTERO', 'NUM_REAL', 'CADENA', 'TRUE', 'FALSE']:
                salida.append(lexema)
            elif lexema == '(':
                pila_operadores.append(lexema)
            elif lexema == ')':
                while pila_operadores and pila_operadores[-1] != '(':
                    salida.append(pila_operadores.pop())
                if pila_operadores and pila_operadores[-1] == '(':
                    pila_operadores.pop()
            elif tipo in ['OP_ARITMETICO', 'OP_RELACIONAL', 'OP_LOGICO'] or lexema in precedencia:
                while (pila_operadores and pila_operadores[-1] != '(' and 
                       precedencia.get(pila_operadores[-1], 0) >= precedencia.get(lexema, 0)):
                    salida.append(pila_operadores.pop())
                pila_operadores.append(lexema)

        while pila_operadores:
            salida.append(pila_operadores.pop())

        return salida

    def generar_desde_posfijo(self, posfijo):
        pila = []
        operadores = {
            '+', '-', '*', '/', '%',
            '>', '<', '>=', '<=', '==', '!=',
            '&&', '||'
        }
        
        for elemento in posfijo:
            if elemento not in operadores:
                pila.append(elemento)
            else:
                if len(pila) >= 2:
                    op2 = pila.pop()
                    op1 = pila.pop()
                    
                    if not str(op1).startswith("T"):
                        temp = self.nueva_temporal()
                        self.agregar_triplo(temp, op1, '=')
                    else:
                        temp = op1
                        
                    self.agregar_triplo(temp, op2, elemento)
                    pila.append(temp)
                
        return pila[0] if pila else None

    def procesar_tokens(self, tokens):
        self.procesar_bloque(tokens, 0, False)

    def procesar_bloque(self, tokens, i, es_sub_bloque):
        while i < len(tokens):
            t = tokens[i]
            lex = t['lexema']
            tipo = t['tipo']
            
            if lex == '}':
                if es_sub_bloque:
                    return i + 1
                else:
                    i += 1
                    continue
                    
            elif tipo in ['TIPO_ENTERO', 'TIPO_REAL', 'TIPO_CADENA'] and i + 1 < len(tokens) and tokens[i+1]['tipo'] == 'IDENTIFICADOR' and i + 2 < len(tokens) and tokens[i+2]['lexema'] == '(':
                nombre_func = tokens[i+1]['lexema']
                while i < len(tokens) and tokens[i]['lexema'] != '{':
                    i += 1
                if i < len(tokens): i += 1
                
                idx_jmp_fin = len(self.triplos)
                self.agregar_triplo('', '', 'JMP')
                
                self.funciones[nombre_func] = self.linea_actual
                
                old_ret_jmps = self.ret_jmps
                self.ret_jmps = []
                
                i = self.procesar_bloque(tokens, i, True)
                
                self.triplos[idx_jmp_fin][2] = str(self.linea_actual)
                
                for idx in self.ret_jmps:
                    self.triplos[idx][2] = str(self.linea_actual)
                    
                self.ret_jmps = old_ret_jmps
                
            elif tipo in ['TIPO_ENTERO', 'TIPO_REAL', 'TIPO_CADENA']:
                while i < len(tokens) and tokens[i]['lexema'] != ';':
                    i += 1
                if i < len(tokens): i += 1
                    
            elif tipo == 'IDENTIFICADOR' and i + 1 < len(tokens) and tokens[i+1]['lexema'] == '=':
                id_destino = lex
                i += 2
                exp = []
                self.contador_temp = 1
                while i < len(tokens) and tokens[i]['lexema'] != ';':
                    exp.append(tokens[i])
                    i += 1
                if i < len(tokens): i += 1
                
                es_llamada = False
                if len(exp) >= 3 and exp[0]['tipo'] == 'IDENTIFICADOR' and exp[1]['lexema'] == '(' and exp[2]['lexema'] == ')':
                    es_llamada = True
                    nombre_llamada = exp[0]['lexema']
                    linea_destino = self.funciones.get(nombre_llamada, '')
                    
                    self.agregar_triplo('', str(linea_destino), 'JMP')
                    
                    temp = self.nueva_temporal()
                    self.agregar_triplo(temp, 'RET', '=')
                    self.agregar_triplo(id_destino, temp, '=')
                    
                if not es_llamada and exp:
                    posfijo = self.infijo_a_posfijo(exp)
                    res = self.generar_desde_posfijo(posfijo)
                    if res:
                        if not str(res).startswith("T"):
                            temp = self.nueva_temporal()
                            self.agregar_triplo(temp, res, '=')
                            res = temp
                        self.agregar_triplo(id_destino, res, '=')
                        
            elif lex == 'if':
                i += 2
                exp = []
                self.contador_temp = 1
                while i < len(tokens) and tokens[i]['lexema'] != ')':
                    exp.append(tokens[i])
                    i += 1
                if i < len(tokens): i += 1
                if i < len(tokens) and tokens[i]['lexema'] == '{': i += 1
                
                posfijo = self.infijo_a_posfijo(exp)
                res_cond = self.generar_desde_posfijo(posfijo)
                var_cond = res_cond if res_cond else ''
                
                idx_true = len(self.triplos)
                self.agregar_triplo(var_cond, 'TRUE', '')
                idx_false = len(self.triplos)
                self.agregar_triplo(var_cond, 'FALSE', '')
                
                self.triplos[idx_true][3] = str(self.linea_actual)
                
                i = self.procesar_bloque(tokens, i, True)
                
                if i < len(tokens) and tokens[i]['lexema'] == 'else':
                    idx_jmp = len(self.triplos)
                    self.agregar_triplo('', '', 'JMP')
                    
                    self.triplos[idx_false][3] = str(self.linea_actual)
                    
                    if i + 1 < len(tokens) and tokens[i+1]['lexema'] == '{':
                        i += 2
                    else:
                        i += 1
                        
                    i = self.procesar_bloque(tokens, i, True)
                    self.triplos[idx_jmp][2] = str(self.linea_actual)
                else:
                    self.triplos[idx_false][3] = str(self.linea_actual)
                    
            elif lex == 'while':
                inicio_cond = self.linea_actual
                i += 2
                exp = []
                self.contador_temp = 1
                while i < len(tokens) and tokens[i]['lexema'] != ')':
                    exp.append(tokens[i])
                    i += 1
                if i < len(tokens): i += 1
                if i < len(tokens) and tokens[i]['lexema'] == '{': i += 1
                
                posfijo = self.infijo_a_posfijo(exp)
                res_cond = self.generar_desde_posfijo(posfijo)
                var_cond = res_cond if res_cond else ''
                
                idx_true = len(self.triplos)
                self.agregar_triplo(var_cond, 'TRUE', '')
                idx_false = len(self.triplos)
                self.agregar_triplo(var_cond, 'FALSE', '')
                
                self.triplos[idx_true][3] = str(self.linea_actual)
                
                i = self.procesar_bloque(tokens, i, True)
                
                self.agregar_triplo('', str(inicio_cond), 'JMP')
                self.triplos[idx_false][3] = str(self.linea_actual)
                
            elif lex == 'do':
                inicio_do = self.linea_actual
                if i + 1 < len(tokens) and tokens[i+1]['lexema'] == '{':
                    i += 2
                else:
                    i += 1
                    
                i = self.procesar_bloque(tokens, i, True)
                
                if i < len(tokens) and tokens[i]['lexema'] == 'while':
                    i += 2
                    exp = []
                    self.contador_temp = 1
                    while i < len(tokens) and tokens[i]['lexema'] != ')':
                        exp.append(tokens[i])
                        i += 1
                    if i < len(tokens): i += 1
                    if i < len(tokens) and tokens[i]['lexema'] == ';': i += 1
                    
                    posfijo = self.infijo_a_posfijo(exp)
                    res_cond = self.generar_desde_posfijo(posfijo)
                    var_cond = res_cond if res_cond else ''
                    
                    self.agregar_triplo(var_cond, 'TRUE', str(inicio_do))
                    self.agregar_triplo(var_cond, 'FALSE', str(self.linea_actual + 1))
                    
            elif lex == 'for':
                i += 2
                
                if i < len(tokens) and tokens[i]['tipo'] == 'IDENTIFICADOR':
                    id_destino = tokens[i]['lexema']
                    i += 2
                    exp = []
                    self.contador_temp = 1
                    while i < len(tokens) and tokens[i]['lexema'] != ';':
                        exp.append(tokens[i])
                        i += 1
                    if i < len(tokens): i += 1
                    
                    posfijo = self.infijo_a_posfijo(exp)
                    res = self.generar_desde_posfijo(posfijo)
                    if res:
                        if not str(res).startswith("T"):
                            temp = self.nueva_temporal()
                            self.agregar_triplo(temp, res, '=')
                            res = temp
                        self.agregar_triplo(id_destino, res, '=')
                        
                inicio_cond = self.linea_actual
                
                exp_cond = []
                self.contador_temp = 1
                while i < len(tokens) and tokens[i]['lexema'] != ';':
                    exp_cond.append(tokens[i])
                    i += 1
                if i < len(tokens): i += 1
                
                posfijo_cond = self.infijo_a_posfijo(exp_cond)
                res_cond = self.generar_desde_posfijo(posfijo_cond)
                var_cond = res_cond if res_cond else ''
                
                idx_true = len(self.triplos)
                self.agregar_triplo(var_cond, 'TRUE', '')
                idx_false = len(self.triplos)
                self.agregar_triplo(var_cond, 'FALSE', '')
                
                id_inc = tokens[i]['lexema']
                i += 2
                exp_inc = []
                while i < len(tokens) and tokens[i]['lexema'] != ')':
                    exp_inc.append(tokens[i])
                    i += 1
                if i < len(tokens): i += 1
                if i < len(tokens) and tokens[i]['lexema'] == '{': i += 1
                
                self.triplos[idx_true][3] = str(self.linea_actual)
                
                i = self.procesar_bloque(tokens, i, True)
                
                self.contador_temp = 1
                posfijo_inc = self.infijo_a_posfijo(exp_inc)
                res_inc = self.generar_desde_posfijo(posfijo_inc)
                if res_inc:
                    if not str(res_inc).startswith("T"):
                        temp = self.nueva_temporal()
                        self.agregar_triplo(temp, res_inc, '=')
                        res_inc = temp
                    self.agregar_triplo(id_inc, res_inc, '=')
                    
                self.agregar_triplo('', str(inicio_cond), 'JMP')
                self.triplos[idx_false][3] = str(self.linea_actual)
                
            elif lex == 'return':
                i += 1
                exp = []
                self.contador_temp = 1
                while i < len(tokens) and tokens[i]['lexema'] != ';':
                    exp.append(tokens[i])
                    i += 1
                if i < len(tokens): i += 1
                
                posfijo = self.infijo_a_posfijo(exp)
                res = self.generar_desde_posfijo(posfijo)
                if res:
                    if not str(res).startswith("T"):
                        temp = self.nueva_temporal()
                        self.agregar_triplo(temp, res, '=')
                        res = temp
                    self.agregar_triplo('RET', res, '=')
                
                idx_ret = len(self.triplos)
                self.agregar_triplo('', '', 'JMP')
                self.ret_jmps.append(idx_ret)
                    
            else:
                i += 1
                
        return i

    # ==============================================================
    #                      BLOQUE DE OPTIMIZACIONES
    # ==============================================================
    def aplicar_optimizaciones(self):
        self.optimizar_operaciones_algebraicas()
        self.renumerar_lineas_y_saltos()
        self.optimizacion_mirilla()

    def optimizar_operaciones_algebraicas(self):
        # Técnica 4 (Equipo 8)
        self.lineas_eliminadas = set()
        triplos_optimizados = []
        i = 0
        while i < len(self.triplos):
            t = self.triplos[i]
            if t[3] in ['+', '-', '*', '/']:
                if (t[3] == '+' and str(t[2]) == '0') or \
                   (t[3] == '-' and str(t[2]) == '0') or \
                   (t[3] == '*' and str(t[2]) == '1') or \
                   (t[3] == '/' and str(t[2]) == '1'):
                    self.lineas_eliminadas.add(t[0])
                    i += 1
                    continue
                    
            if i > 0 and t[3] in ['*', '+'] and len(triplos_optimizados) > 0:
                t_prev = triplos_optimizados[-1]
                if t_prev[1] == t[1] and t_prev[3] == '=':
                    val_izq = str(t_prev[2])
                    if (t[3] == '*' and val_izq == '1') or \
                       (t[3] == '+' and val_izq == '0'):
                        self.lineas_eliminadas.add(t[0])
                        triplos_optimizados.pop()
                        t_nuevo = [t_prev[0], t[1], t[2], '=']
                        triplos_optimizados.append(t_nuevo)
                        i += 1
                        continue

            triplos_optimizados.append(t)
            i += 1
            
        self.triplos = triplos_optimizados

    def renumerar_lineas_y_saltos(self):
        mapa_lineas = {}
        todas_las_lineas = [t[0] for t in self.triplos] + list(self.lineas_eliminadas)
        
        for old_line in sorted(todas_las_lineas, reverse=True):
            if old_line in self.lineas_eliminadas:
                next_valid = old_line + 1
                while next_valid in self.lineas_eliminadas:
                    next_valid += 1
                mapa_lineas[old_line] = mapa_lineas.get(next_valid, next_valid)
            else:
                mapa_lineas[old_line] = old_line

        nuevo_numero = 1
        mapa_final = {}
        for t in self.triplos:
            mapa_final[t[0]] = nuevo_numero
            t[0] = nuevo_numero
            nuevo_numero += 1
            
        for t in self.triplos:
            if t[3] == 'JMP' and t[2]:
                try:
                    dest_old = int(t[2])
                    dest_mid = mapa_lineas.get(dest_old, dest_old)
                    t[2] = str(mapa_final.get(dest_mid, dest_mid))
                except ValueError: pass
            elif t[2] in ['TRUE', 'FALSE'] and t[3]:
                try:
                    dest_old = int(t[3])
                    dest_mid = mapa_lineas.get(dest_old, dest_old)
                    t[3] = str(mapa_final.get(dest_mid, dest_mid))
                except ValueError: pass

    def optimizacion_mirilla(self):
        cambios = True
        while cambios:
            cambios = False
            for t in self.triplos:
                if t[3] == 'JMP' and t[2]:
                    try:
                        destino = int(t[2])
                        for target in self.triplos:
                            if target[0] == destino:
                                if target[3] == 'JMP' and target[2]:
                                    if t[2] != target[2]:
                                        t[2] = target[2]
                                        cambios = True
                                break
                    except ValueError: pass
                    
                elif t[2] in ['TRUE', 'FALSE'] and t[3]:
                    try:
                        destino = int(t[3])
                        for target in self.triplos:
                            if target[0] == destino:
                                if target[3] == 'JMP' and target[2]:
                                    if t[3] != target[2]:
                                        t[3] = target[2]
                                        cambios = True
                                break
                    except ValueError: pass

    def exportar_csv(self, nombre_archivo):
        with open(nombre_archivo, mode='w', newline='', encoding='utf-8') as archivo:
            writer = csv.writer(archivo)
            writer.writerow(['Linea', 'Dato Objeto', 'Dato Fuente', 'Operador']) 
            for triplo in self.triplos:
                writer.writerow(triplo)

    def imprimir_tabla_consola(self):
        print("\n" + "="*60)
        print("                 TRIPLOS GENERADOS             ")
        print("="*60)
        if not self.triplos:
            print("No se generaron triplos.")
            return
            
        separador = f"+-{'-'*5}-+-{'-'*12}-+-{'-'*15}-+-{'-'*10}-+"
        print(separador)
        print(f"| {'Linea'.ljust(5)} | {'Dato Objeto'.ljust(12)} | {'Dato Fuente'.ljust(15)} | {'Operador'.ljust(10)} |")
        print(separador)
        for t in self.triplos:
            print(f"| {str(t[0]).ljust(5)} | {str(t[1]).ljust(12)} | {str(t[2]).ljust(15)} | {str(t[3]).ljust(10)} |")
        print(separador)