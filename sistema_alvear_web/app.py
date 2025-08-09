from flask import Flask, render_template, request, jsonify, redirect, url_for
import json
import os
from datetime import datetime

app = Flask(__name__)

# Configuración
DATA_DIR = 'data'
STOCK_FILE = os.path.join(DATA_DIR, 'stock.json')
UMBRALES_FILE = os.path.join(DATA_DIR, 'umbrales_config.json')

# =====================================
# FUNCIONES AUXILIARES
# =====================================

def verificar_archivos_datos():
    """Verifica que existan los archivos de datos necesarios"""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    
    if not os.path.exists(STOCK_FILE):
        with open(STOCK_FILE, 'w', encoding='utf-8') as f:
            json.dump({}, f, ensure_ascii=False, indent=2)
    
    if not os.path.exists(UMBRALES_FILE):
        with open(UMBRALES_FILE, 'w', encoding='utf-8') as f:
            json.dump({}, f, ensure_ascii=False, indent=2)

def cargar_stock():
    """Carga los datos de stock desde el archivo JSON"""
    try:
        with open(STOCK_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def guardar_stock(stock_data):
    """Guarda los datos de stock en el archivo JSON"""
    with open(STOCK_FILE, 'w', encoding='utf-8') as f:
        json.dump(stock_data, f, ensure_ascii=False, indent=2)

def cargar_umbrales():
    """Carga la configuración de umbrales desde el archivo JSON"""
    try:
        with open(UMBRALES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def guardar_umbrales(umbrales_data):
    """Guarda la configuración de umbrales en el archivo JSON"""
    with open(UMBRALES_FILE, 'w', encoding='utf-8') as f:
        json.dump(umbrales_data, f, ensure_ascii=False, indent=2)

def calcular_estadisticas():
    """Calcula estadísticas generales del depósito"""
    stock = cargar_stock()
    umbrales = cargar_umbrales()
    
    total_productos = len(stock)
    productos_criticos = 0
    valor_total_stock = 0
    productos_sin_stock = 0
    
    for codigo, item in stock.items():
        cantidad = item.get('cantidad', 0)
        precio = item.get('precio_unitario', 0)
        valor_total_stock += cantidad * precio
        
        if cantidad == 0:
            productos_sin_stock += 1
        
        umbral_critico = umbrales.get(codigo, {}).get('critico', 0)
        if cantidad <= umbral_critico:
            productos_criticos += 1
    
    return {
        'total_productos': total_productos,
        'productos_criticos': productos_criticos,
        'valor_total_stock': valor_total_stock,
        'productos_sin_stock': productos_sin_stock,
        'porcentaje_criticos': round((productos_criticos / total_productos * 100) if total_productos > 0 else 0, 1)
    }

# =====================================
# RUTAS PRINCIPALES
# =====================================

@app.route('/')
def index():
    """Página principal con selector de módulos"""
    return render_template('selector_modulos.html')

# =====================================
# MÓDULO DEPÓSITO
# =====================================

@app.route('/deposito')
def deposito_dashboard():
    """Redirige al dashboard del depósito"""
    return redirect(url_for('deposito_dashboard_view'))

@app.route('/deposito/dashboard')
def deposito_dashboard_view():
    """Dashboard principal del depósito"""
    estadisticas = calcular_estadisticas()
    return render_template('deposito/dashboard_moderno.html', estadisticas=estadisticas)

@app.route('/deposito/stock')
def deposito_stock():
    """Página de gestión de stock"""
    stock = cargar_stock()
    umbrales = cargar_umbrales()
    
    # Enriquecer datos con información de estado
    stock_enriquecido = {}
    for codigo, item in stock.items():
        item_copia = item.copy()
        umbral_config = umbrales.get(codigo, {})
        item_copia['umbral_critico'] = umbral_config.get('critico', 0)
        item_copia['umbral_minimo'] = umbral_config.get('minimo', 0)
        
        # Determinar estado del producto
        cantidad = item.get('cantidad', 0)
        if cantidad == 0:
            item_copia['estado'] = 'sin_stock'
        elif cantidad <= umbral_config.get('critico', 0):
            item_copia['estado'] = 'critico'
        elif cantidad <= umbral_config.get('minimo', 0):
            item_copia['estado'] = 'bajo'
        else:
            item_copia['estado'] = 'normal'
        
        stock_enriquecido[codigo] = item_copia
    
    return render_template('deposito/stock_moderno.html', stock=stock_enriquecido)

@app.route('/deposito/ingreso')
def deposito_ingreso():
    """Página de ingreso de productos"""
    stock = cargar_stock()
    return render_template('deposito/ingreso_moderno.html', stock=stock)

@app.route('/deposito/configuracion')
def deposito_configuracion():
    """Página de configuración del depósito"""
    stock = cargar_stock()
    umbrales = cargar_umbrales()
    return render_template('deposito/configuracion_moderno.html', stock=stock, umbrales=umbrales)

# =====================================
# API DEL DEPÓSITO
# =====================================

@app.route('/api/deposito/productos', methods=['GET'])
def api_obtener_productos():
    """Obtiene todos los productos del depósito"""
    stock = cargar_stock()
    return jsonify(stock)

@app.route('/api/deposito/producto/<codigo>', methods=['GET'])
def api_obtener_producto(codigo):
    """Obtiene un producto específico por código"""
    stock = cargar_stock()
    if codigo in stock:
        return jsonify(stock[codigo])
    return jsonify({'error': 'Producto no encontrado'}), 404

@app.route('/api/deposito/ingresar', methods=['POST'])
def api_ingresar_producto():
    """Registra el ingreso de productos al depósito"""
    try:
        data = request.get_json()
        stock = cargar_stock()
        
        codigo = data.get('codigo', '').upper()
        cantidad = int(data.get('cantidad', 0))
        
        if not codigo:
            return jsonify({'success': False, 'error': 'Código de producto requerido'}), 400
        
        if cantidad <= 0:
            return jsonify({'success': False, 'error': 'La cantidad debe ser mayor a cero'}), 400
        
        # Si el producto ya existe, sumar la cantidad
        if codigo in stock:
            stock[codigo]['cantidad'] += cantidad
            stock[codigo]['ultima_modificacion'] = datetime.now().isoformat()
            mensaje = f'Se agregaron {cantidad} unidades al producto {codigo}'
        else:
            # Crear nuevo producto
            stock[codigo] = {
                'descripcion': data.get('descripcion', ''),
                'cantidad': cantidad,
                'precio_unitario': float(data.get('precio_unitario', 0)),
                'categoria': data.get('categoria', ''),
                'ubicacion': data.get('ubicacion', ''),
                'fecha_creacion': datetime.now().isoformat(),
                'ultima_modificacion': datetime.now().isoformat()
            }
            mensaje = f'Producto {codigo} creado con {cantidad} unidades'
        
        guardar_stock(stock)
        return jsonify({'success': True, 'message': mensaje})
    
    except ValueError:
        return jsonify({'success': False, 'error': 'Datos numéricos inválidos'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': f'Error interno: {str(e)}'}), 500

@app.route('/api/deposito/egresar', methods=['POST'])
def api_egresar_producto():
    """Registra el egreso de productos del depósito"""
    try:
        data = request.get_json()
        stock = cargar_stock()
        
        codigo = data.get('codigo', '').upper()
        cantidad = int(data.get('cantidad', 0))
        motivo = data.get('motivo', 'Egreso manual')
        
        if not codigo:
            return jsonify({'success': False, 'error': 'Código de producto requerido'}), 400
        
        if cantidad <= 0:
            return jsonify({'success': False, 'error': 'La cantidad debe ser mayor a cero'}), 400
        
        if codigo not in stock:
            return jsonify({'success': False, 'error': 'Producto no encontrado'}), 404
        
        cantidad_actual = stock[codigo].get('cantidad', 0)
        if cantidad_actual < cantidad:
            return jsonify({
                'success': False, 
                'error': f'Stock insuficiente. Disponible: {cantidad_actual}, Solicitado: {cantidad}'
            }), 400
        
        # Realizar el egreso
        stock[codigo]['cantidad'] -= cantidad
        stock[codigo]['ultima_modificacion'] = datetime.now().isoformat()
        
        # Registrar el movimiento (opcional: se podría guardar en un log)
        mensaje = f'Egresadas {cantidad} unidades de {codigo}. Stock actual: {stock[codigo]["cantidad"]}'
        
        guardar_stock(stock)
        return jsonify({'success': True, 'message': mensaje})
    
    except ValueError:
        return jsonify({'success': False, 'error': 'Datos numéricos inválidos'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': f'Error interno: {str(e)}'}), 500

@app.route('/api/deposito/umbrales', methods=['POST'])
def api_configurar_umbrales():
    """Configura los umbrales de stock para un producto"""
    try:
        data = request.get_json()
        umbrales = cargar_umbrales()
        
        codigo = data.get('codigo', '').upper()
        umbral_critico = int(data.get('critico', 0))
        umbral_minimo = int(data.get('minimo', 0))
        
        if not codigo:
            return jsonify({'success': False, 'error': 'Código de producto requerido'}), 400
        
        if umbral_critico < 0 or umbral_minimo < 0:
            return jsonify({'success': False, 'error': 'Los umbrales no pueden ser negativos'}), 400
        
        if umbral_critico > umbral_minimo:
            return jsonify({'success': False, 'error': 'El umbral crítico no puede ser mayor al mínimo'}), 400
        
        umbrales[codigo] = {
            'critico': umbral_critico,
            'minimo': umbral_minimo,
            'fecha_configuracion': datetime.now().isoformat()
        }
        
        guardar_umbrales(umbrales)
        return jsonify({'success': True, 'message': f'Umbrales configurados para {codigo}'})
    
    except ValueError:
        return jsonify({'success': False, 'error': 'Valores numéricos inválidos'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': f'Error interno: {str(e)}'}), 500

# =====================================
# MÓDULOS EN DESARROLLO
# =====================================

@app.route('/tejeduria')
def tejeduria_dashboard():
    """Módulo de tejeduría en desarrollo"""
    return render_template('en_desarrollo.html', modulo="Tejeduría")

@app.route('/mecanica')
def mecanica_dashboard():
    """Módulo de mecánica en desarrollo"""
    return render_template('en_desarrollo.html', modulo="Mecánica")

@app.route('/gerencia')
def gerencia_dashboard():
    """Módulo de gerencia en desarrollo"""
    return render_template('en_desarrollo.html', modulo="Gerencia")

# =====================================
# MANEJO DE ERRORES
# =====================================

@app.errorhandler(404)
def page_not_found(e):
    """Página no encontrada"""
    return render_template('en_desarrollo.html', modulo="Página no encontrada"), 404

@app.errorhandler(500)
def internal_server_error(e):
    """Error interno del servidor"""
    return render_template('en_desarrollo.html', modulo="Error del sistema"), 500

# =====================================
# INICIALIZACIÓN
# =====================================

if __name__ == '__main__':
    verificar_archivos_datos()
    print(" Sistema Alvear - Módulo Depósito")
    print(" Iniciando servidor...")
    print(" Accede desde: http://localhost:5000")
    print(" O desde tu red: http://192.168.1.36:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
