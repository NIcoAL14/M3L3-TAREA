# Importar
from flask import Flask, render_template, request
from datetime import datetime


app = Flask(__name__)

def result_calculate(size, lights, device):
    # Variables que permiten calcular el consumo energético de los aparatos
    home_coef = 100
    light_coef = 0.04
    devices_coef = 5   
    return size * home_coef + lights * light_coef + device * devices_coef 

def submit_form(size, lights, device, result):
    # Guardar los datos del formulario en form.txt
    try:
        with open('form.txt', 'a', encoding='utf-8') as f:
            f.write(f"Tamaño del hogar: {size}\n")
            f.write(f"Número de lámparas: {lights}\n")
            f.write(f"Número de dispositivos: {device}\n")
            f.write(f"Resultado de eficiencia energética: {result} kWh\n")
            f.write(f"Fecha y hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("---\n")
            f.flush()  # Forzar escritura inmediata
        print(f"Datos guardados correctamente: {size}, {lights}, {device}, {result}")
    except Exception as e:
        print(f"Error al guardar datos: {e}")
        # Intentar crear nuevo archivo si hay error
        try:
            with open('form.txt', 'w', encoding='utf-8') as f:
                f.write(f"Tamaño del hogar: {size}\n")
                f.write(f"Número de lámparas: {lights}\n")
                f.write(f"Número de dispositivos: {device}\n")
                f.write(f"Resultado de eficiencia energética: {result} kWh\n")
                f.write(f"Fecha y hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("---\n")
                f.flush()
        except Exception as e2:
            print(f"Error crítico al guardar datos: {e2}") 

# La primera página
@app.route('/')
def index():
    return render_template('index.html')

# La segunda página
@app.route('/<size>')
def lights(size):
    return render_template(
                            'lights.html', 
                            size=size
                           )

# La tercera página
@app.route('/<size>/<lights>')
def electronics(size, lights):
    return render_template(
                            'electronics.html',
                            size = size, 
                            lights = lights                           
                           )

# Cálculo
@app.route('/<size>/<lights>/<device>')
def end(size, lights, device):
    try:
        # Convertir a float para manejar valores decimales
        size_val = float(size)
        lights_val = float(lights)
        device_val = float(device)
        
        result = result_calculate(size_val, lights_val, device_val)
        # Guardar datos en form.txt
        submit_form(size, lights, device, result)
        return render_template('end.html', 
                                result=result
                            )
    except ValueError as e:
        print(f"ValueError: {e} - Valores recibidos: size={size}, lights={lights}, device={device}")
        # Valores por defecto si hay error
        result = result_calculate(1.0, 1.0, 1.0)
        submit_form("1", "1", "1", result)
        return render_template('end.html', 
                                result=result
                            )

# Página de resultados del formulario
@app.route('/form_result')
def form_result():
    # Leer los datos del archivo form.txt
    try:
        with open('form.txt', 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        content = "No hay datos guardados todavía."
    
    return render_template('form_result.html', form_data=content)

# Página para gestionar datos guardados
@app.route('/manage_data')
def manage_data():
    # Leer los datos del archivo form.txt
    try:
        with open('form.txt', 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        content = "No hay datos guardados todavía."
    
    return render_template('manage_data.html', form_data=content)

# Guardar datos (confirmar)
@app.route('/save_data')
def save_data():
    # Los datos ya están guardados, solo mostramos confirmación
    return render_template('confirmation.html', 
                         message="✅ Datos guardados correctamente",
                         action="guardados",
                         redirect_url="/")

# Rechazar datos (eliminar)
@app.route('/reject_data')
def reject_data():
    try:
        # Eliminar el archivo de datos
        import os
        if os.path.exists('form.txt'):
            os.remove('form.txt')
        return render_template('confirmation.html', 
                             message="❌ Datos rechazados y eliminados",
                             action="eliminados",
                             redirect_url="/")
    except Exception as e:
        return render_template('confirmation.html', 
                             message=f"Error al eliminar datos: {e}",
                             action="error",
                             redirect_url="/")
app.run(debug=True)
