import tkinter as tk
from tkinter import scrolledtext, messagebox
import os

from lexico import tokenizar
from semantico import TablaSimbolos, AnalizadorSemantico
from intermedio import GeneradorTriplos

def ejecutar_compilador():
    codigo_entrada = entrada_codigo.get("1.0", tk.END).strip()
    
    if not codigo_entrada:
        messagebox.showwarning("Advertencia", "Por favor ingresa el código de entrada.")
        return
    
    tokens_generados = tokenizar(codigo_entrada)
    
    tabla = TablaSimbolos()
    tabla.procesar_tokens(tokens_generados)
    
    analizador = AnalizadorSemantico(tabla.simbolos)
    analizador.analizar(tokens_generados)
    
    generador_triplos = GeneradorTriplos()
    generador_triplos.procesar_tokens(tokens_generados)
      
    generador_triplos.aplicar_optimizaciones()
    
    try:
        directorio_script = os.path.dirname(os.path.abspath(__file__))
        ruta_simbolos = os.path.join(directorio_script, 'tabla_simbolos_eq8.csv')
        ruta_errores = os.path.join(directorio_script, 'tabla_errores_eq8.csv')
        ruta_triplos = os.path.join(directorio_script, 'tabla_triplos_eq8.csv')
        
        tabla.exportar_csv(ruta_simbolos)
        analizador.exportar_csv(ruta_errores)
        generador_triplos.exportar_csv(ruta_triplos)
        
    except PermissionError:
        messagebox.showerror(
            "Archivo en uso", 
            "No se pueden guardar los archivos CSV porque están abiertos.\n\nPor favor, ciérralos e intenta analizar de nuevo."
        )
        return
    
    print("\n" + "="*55)
    print("        ANÁLISIS DE CÓDIGO COMPLETADO            ")
    print("="*55)
    tabla.imprimir_tabla_consola()
    analizador.imprimir_tabla_consola()
    generador_triplos.imprimir_tabla_consola()

    mensaje = "Análisis completado exitosamente.\n\n"
    if analizador.errores:
        mensaje += f"Se encontraron {len(analizador.errores)} error(es) semántico(s).\n"
    else:
        mensaje += "No se encontraron errores semánticos.\n"
        
    mensaje += f"\nSe generaron los archivos CSV en:\n{directorio_script}"
    messagebox.showinfo("Resultados", mensaje)

ventana = tk.Tk()
ventana.title("Compilador - Generación de Código Intermedio")
ventana.geometry("700x500")
ventana.configure(padx=20, pady=20)

lbl_instruccion = tk.Label(ventana, text="Código de entrada:", font=("Arial", 12, "bold"))
lbl_instruccion.pack(anchor="w", pady=(0, 10))

entrada_codigo = scrolledtext.ScrolledText(ventana, width=80, height=18, font=("Consolas", 11))
entrada_codigo.pack(fill=tk.BOTH, expand=True)

codigo_por_defecto = """RED jerBase1, jerResult1, jerExtra1;

RED jerSuma1() {
    RED jerTemp1;
    jerTemp1 = 50 + 0; 
    return jerTemp1;
}

RED jerEnvoltura1() {
    RED jerTemp2;
    jerTemp2 = jerSuma1();
    return jerTemp2;
}

jerBase1 = 10;
jerResult1 = jerBase1 * 1;
jerExtra1 = jerResult1 - 0;

while (jerExtra1 < 20) {
    jerBase1 = jerEnvoltura1();
    jerExtra1 = jerExtra1 + 1;
}"""

entrada_codigo.insert(tk.END, codigo_por_defecto)

btn_analizar = tk.Button(
    ventana, 
    text="Ejecutar Compilador", 
    command=ejecutar_compilador,
    font=("Arial", 11, "bold"),
    bg="#4CAF50",
    fg="white",
    pady=10
)
btn_analizar.pack(fill=tk.X, pady=(20, 0))

ventana.mainloop()