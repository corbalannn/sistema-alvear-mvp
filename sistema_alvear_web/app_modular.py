from flask import Flask, render_template, request, jsonify, redirect, url_for
import json
import os
from datetime import datetime
from collections import defaultdict

app = Flask(__name__)

# Configuración de rutas de datos
DATA_DIR = 'data'
STOCK_FILE = os.path.join(DATA_DIR, 'stock.json')
UMBRALES_FILE = os.path.join(DATA_DIR, 'umbrales_config.json')

# Catálogo completo de hilos (importado desde deposito_moderno.py)
CATALOGO_DE_HILOS = {
    "Algodón":{
        "10/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
        "12/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
        "14/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
        "16/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
        "20/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
        "24/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
        "28/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
        "30/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
    },
    "Snow": {
        "20/1": { "caracteristica": ["Estándar"] },
        "30/1": { "caracteristica": ["Estándar"] },
    },
    "Spun": {
        "24/1": { "caracteristica": ["Estándar"] },
        "30/1": { "caracteristica": ["Estándar"] },
    },
    "Poal": {
        "10/1": { "caracteristica": ["Estándar"] },
        "20/1": { "caracteristica": ["Estándar"] },
        "24/1": { "caracteristica": ["Estándar"] },
        "30/1": { "caracteristica": ["Estándar"] },
    },
    "Melange": {
        "20/1": { "caracteristica": ["6%", "15%", "25%", "50%", "75%", "100%"] },
        "24/1": { "caracteristica": ["6%", "15%", "25%", "50%", "75%", "100%"] },
        "30/1": { "caracteristica": ["6%", "15%", "25%", "50%", "75%", "100%"] },
    },
    "Poliester": {
        "75/72": { "caracteristica": ["Estándar"] },
        "75/36": { "caracteristica": ["Estándar"] },
        "150/48": { "caracteristica": ["Estándar"] },
        "150/144": { "caracteristica": ["Estándar"] },
    },
    "Elastano": {
        "20": { "caracteristica": ["Estándar"] },
        "40": { "caracteristica": ["Estándar"] },
        "70": { "caracteristica": ["Estándar"] },
    }
}

# Lista de colores disponibles
LISTA_DE_COLORES = ["crudo", "blanco", "negro"]

# Lista de formatos disponibles
LISTA_DE_FORMATOS = ["cajas", "Palletizado"]

# Lista de ubicaciones disponibles  
LISTA_DE_UBICACIONES = ["deposito de descarga", "deposito principal", "deposito tejeduria", "deposito auxiliar"]

# Lista de proveedores disponibles
LISTA_DE_PROVEEDORES = {
    "T&N Platex": {
        "nombre": "T&N Platex",
        "descripcion": "Empresa textil especializada en hilados de algodón",
        "logo_url": "/static/images/proveedores/tn_platex.png",
        "colores_corporativos": ["#4f46e5", "#ffffff"],
        "productos": ["Algodón", "Melange"]
    },
    "Tecotex": {
        "nombre": "Tecotex S.A.", 
        "descripcion": "Líderes en producción de hilado y tejido plano desde 1950",
        "logo_url": "/static/images/proveedores/tecotex.png",
        "colores_corporativos": ["#1a365d", "#ffffff"],
        "productos": ["Algodón", "Snow", "Spun", "Poliester"]
    },
    "Emilio Alal": {
        "nombre": "Emilio Alal S.A.",
        "descripcion": "Empresa textil argentina con tradición en hilados especiales",
        "logo_url": "/static/images/proveedores/emilio_alal.png",
        "colores_corporativos": ["#059669", "#ffffff"],
        "productos": ["Poal", "Elastano", "Melange"]
    }
}

# Parámetros de carga por defecto
PARAMETROS_CARGA_DEFAULT = {
    "cajas": {
        "kilos_por_caja": 25,
        "conos_por_caja": 12,
        "descripcion_cono": "Conos estándar"
    },
    "Palletizado": {
        "kilos_por_pallet": 500,
        "cajas_por_pallet": 20,
        "descripcion": "Pallet estándar"
    }
}

# Umbrales de stock bajo por defecto (importado desde deposito_moderno.py)
UMBRALES_STOCK_BAJO_DEFAULT = {
    "Algodón": {"cajas": 10, "Palletizado": 3},
    "Snow": {"cajas": 8, "Palletizado": 2},
    "Spun": {"cajas": 8, "Palletizado": 2},
    "Poal": {"cajas": 12, "Palletizado": 4},
    "Melange": {"cajas": 6, "Palletizado": 2},
    "Poliester": {"cajas": 5, "Palletizado": 1},
    "Elastano": {"cajas": 3, "Palletizado": 1}
}

# Verificar que los archivos de datos existen
def verificar_archivos_datos():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    
    if not os.path.exists(STOCK_FILE):
        with open(STOCK_FILE, 'w', encoding='utf-8') as f:
            json.dump({}, f, ensure_ascii=False, indent=2)
    
    if not os.path.exists(UMBRALES_FILE):
        with open(UMBRALES_FILE, 'w', encoding='utf-8') as f:
            json.dump(UMBRALES_STOCK_BAJO_DEFAULT, f, ensure_ascii=False, indent=2)

def cargar_stock():
    try:
        with open(STOCK_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
            # Si es una lista (formato antiguo), convertir a diccionario
            if isinstance(data, list):
                stock_dict = {}
                for item in data:
                    # Generar clave única para cada item
                    key = f"{item.get('tipo', '')}_{item.get('titulo', '')}_{item.get('caracteristica', '')}_{item.get('color', '')}_{item.get('lote', '')}"
                    stock_dict[key] = item
                guardar_stock(stock_dict)
                return stock_dict
            return data
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error cargando stock: {type(e).__name__}: {e}")
        return {}
    except Exception as e:
        print(f"Error inesperado cargando stock: {type(e).__name__}: {e}")
        return {}
    except UnicodeDecodeError:
        # Si hay error de codificación, crear archivo nuevo
        print("Error de codificación detectado, recreando archivo stock.json")
        stock_inicial = {
            "ALG_20_1_Peinado_blanco_L001_A1": {
                "tipo": "Algodón",
                "titulo": "20/1",
                "caracteristica": "Peinado",
                "color": "blanco",
                "formato": "cajas",
                "lote": "L001",
                "ubicacion": "A1",
                "cantidad": 5,
                "kilos_por_caja": 25,
                "conos_por_caja": 12,
                "descripcion_cono": "Conos estándar",
                "fecha_ingreso": "2025-08-09T14:36:00",
                "ultima_modificacion": "2025-08-09T14:36:00"
            },
            "SNOW_30_1_blanco_L002_B2": {
                "tipo": "Snow",
                "titulo": "30/1",
                "color": "blanco",
                "formato": "Palletizado",
                "lote": "L002",
                "ubicacion": "B2",
                "cantidad": 1,
                "kilos_por_pallet": 500,
                "conos_por_pallet": 48,
                "descripcion_cono": "Conos grandes",
                "fecha_ingreso": "2025-08-09T14:36:00",
                "ultima_modificacion": "2025-08-09T14:36:00"
            },
            "MELANGE_24_1_25_crudo_L003_C1": {
                "tipo": "Melange",
                "titulo": "24/1",
                "caracteristica": "25%",
                "color": "crudo",
                "formato": "cajas",
                "lote": "L003",
                "ubicacion": "C1",
                "cantidad": 15,
                "kilos_por_caja": 20,
                "conos_por_caja": 10,
                "descripcion_cono": "Conos melange",
                "fecha_ingreso": "2025-08-09T14:36:00",
                "ultima_modificacion": "2025-08-09T14:36:00"
            },
            "POLIESTER_150_48_negro_L004_D1": {
                "tipo": "Poliester",
                "titulo": "150/48",
                "color": "negro",
                "formato": "cajas",
                "lote": "L004",
                "ubicacion": "D1",
                "cantidad": 3,
                "kilos_por_caja": 30,
                "conos_por_caja": 8,
                "descripcion_cono": "Conos poliester",
                "fecha_ingreso": "2025-08-09T14:36:00",
                "ultima_modificacion": "2025-08-09T14:36:00"
            },
            "ELASTANO_40_negro_L005_E1": {
                "tipo": "Elastano",
                "titulo": "40",
                "color": "negro",
                "formato": "cajas",
                "lote": "L005",
                "ubicacion": "E1",
                "cantidad": 2,
                "kilos_por_caja": 15,
                "conos_por_caja": 6,
                "descripcion_cono": "Conos elastano",
                "fecha_ingreso": "2025-08-09T14:36:00",
                "ultima_modificacion": "2025-08-09T14:36:00"
            }
        }
        guardar_stock(stock_inicial)
        return stock_inicial

def guardar_stock(stock_data):
    try:
        # Asegurar que el directorio existe
        os.makedirs(DATA_DIR, exist_ok=True)
        # Escribir con codificación UTF-8 explícita
        with open(STOCK_FILE, 'w', encoding='utf-8') as f:
            json.dump(stock_data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error guardando stock: {e}")

def cargar_umbrales():
    try:
        with open(UMBRALES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return UMBRALES_STOCK_BAJO_DEFAULT.copy()

def guardar_umbrales(umbrales_data):
    with open(UMBRALES_FILE, 'w', encoding='utf-8') as f:
        json.dump(umbrales_data, f, ensure_ascii=False, indent=2)

def obtener_titulos(tipo_hilado):
    """Obtener títulos disponibles para un tipo de hilado"""
    hilado = CATALOGO_DE_HILOS.get(tipo_hilado)
    if hilado is None:
        return []
    if isinstance(hilado, dict):
        return list(hilado.keys())
    if isinstance(hilado, list):
        return hilado
    return []

def obtener_caracteristicas(tipo_hilado, titulo):
    """Obtener características disponibles"""
    hilado = CATALOGO_DE_HILOS.get(tipo_hilado)
    if hilado is None:
        return []
    if tipo_hilado == "Melange":
        porcentajes = hilado.get(titulo, {}).get("Porcentaje", [])
        return porcentajes
    if isinstance(hilado, dict):
        return hilado.get(titulo, {}).get("caracteristica", [])
    return []

# =====================================
# RUTA PRINCIPAL - SELECTOR DE MÓDULOS
# =====================================

@app.route('/')
def index():
    """Página principal con selector de módulos estilo Office 365"""
    return render_template('selector_modulos.html')

# =====================================
# MÓDULO DEPÓSITO
# =====================================

@app.route('/deposito')
def deposito_dashboard():
    """Dashboard principal del módulo depósito"""
    return redirect(url_for('deposito_dashboard_view'))

@app.route('/deposito/dashboard')
def deposito_dashboard_view():
    """Dashboard del depósito con estadísticas mejoradas"""
    stock = cargar_stock()
    umbrales = cargar_umbrales()
    
    # Estadísticas generales
    total_productos = len(stock)
    productos_criticos = 0
    valor_total_stock = 0
    productos_sin_stock = 0
    
    for codigo, item in stock.items():
        cantidad = item.get('cantidad', 0)
        if cantidad == 0:
            productos_sin_stock += 1
        
        # Obtener umbral según tipo de hilo y formato
        tipo_hilo = item.get('tipo', 'Algodón')
        formato = item.get('formato', 'cajas')
        umbral = umbrales.get(tipo_hilo, {}).get(formato, 0)
        
        if cantidad <= umbral:
            productos_criticos += 1
        
        # Calcular valor (usar precio por kg o unidad según formato)
        if formato == "cajas":
            kilos_por_caja = item.get('kilos_por_caja', 0)
            valor_total_stock += cantidad * kilos_por_caja * 10  # Precio estimado por kg
        elif formato == "Palletizado":
            kilos_por_pallet = item.get('kilos_por_pallet', 0)
            valor_total_stock += cantidad * kilos_por_pallet * 10  # Precio estimado por kg
        else:
            precio = item.get('precio_unitario', 0)
            valor_total_stock += cantidad * precio
    
    estadisticas = {
        'total_productos': total_productos,
        'productos_criticos': productos_criticos,
        'valor_total_stock': valor_total_stock,
        'productos_sin_stock': productos_sin_stock,
        'porcentaje_criticos': round((productos_criticos / total_productos * 100) if total_productos > 0 else 0, 1)
    }
    
    return render_template('deposito/dashboard_moderno.html', 
                         estadisticas=estadisticas, 
                         catalogo=CATALOGO_DE_HILOS,
                         colores=LISTA_DE_COLORES)

@app.route('/api/estadisticas')
def api_estadisticas():
    """API para obtener estadísticas del dashboard"""
    try:
        stock = cargar_stock()
        umbrales = cargar_umbrales()
        
        # Contadores
        total_productos = len(stock)
        total_kilos = 0
        productos_activos = 0
        ubicaciones = set()
        stock_critico = 0
        stock_bajo = 0
        stock_normal = 0
        stock_exceso = 0
        
        for codigo, item in stock.items():
            cantidad = item.get('cantidad', 0)
            ubicacion = item.get('ubicacion', '')
            tipo_hilo = item.get('tipo', 'Algodón')
            formato = item.get('formato', 'cajas')
            
            # Contar productos activos (con stock)
            if cantidad > 0:
                productos_activos += 1
            
            # Sumar ubicaciones únicas
            if ubicacion:
                ubicaciones.add(ubicacion)
            
            # Calcular kilos totales
            if formato == "cajas":
                kilos_por_caja = item.get('kilos_por_caja', 0)
                if kilos_por_caja > 0:
                    total_kilos += cantidad * kilos_por_caja
                else:
                    # Estimación si no hay kilos_por_caja
                    total_kilos += cantidad * 25  # Estimamos 25kg por caja
            
            # Obtener umbrales para el producto
            umbral_bajo = umbrales.get(tipo_hilo, {}).get(formato, 10)
            umbral_critico = max(1, umbral_bajo // 2)  # Crítico es la mitad del bajo
            umbral_exceso = umbral_bajo * 3  # Exceso es 3 veces el umbral bajo
            
            # Clasificar según umbrales
            if cantidad == 0 or cantidad <= umbral_critico:
                stock_critico += 1
            elif cantidad <= umbral_bajo:
                stock_bajo += 1
            elif cantidad >= umbral_exceso:
                stock_exceso += 1
            else:
                stock_normal += 1
        
        estadisticas = {
            'total_productos': total_productos,
            'total_kilos': round(total_kilos, 1),
            'productos_activos': productos_activos,
            'ubicaciones': len(ubicaciones),
            'stock_critico': stock_critico,
            'stock_bajo': stock_bajo,
            'stock_normal': stock_normal,
            'stock_exceso': stock_exceso
        }
        
        return jsonify(estadisticas)
        
    except Exception as e:
        print(f"Error en api_estadisticas: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/graficos')
def api_graficos():
    """API para obtener datos de gráficos"""
    try:
        stock = cargar_stock()
        
        # Datos por tipo de hilado (cantidad de cajas)
        tipos_count = {}
        ubicaciones_count = {}
        
        for codigo, item in stock.items():
            tipo = item.get('tipo', 'Sin tipo')
            ubicacion = item.get('ubicacion', 'Sin ubicación')
            cantidad = item.get('cantidad', 0)
            
            # Contar cajas por tipo
            tipos_count[tipo] = tipos_count.get(tipo, 0) + cantidad
            
            # Contar cajas por ubicación
            ubicaciones_count[ubicacion] = ubicaciones_count.get(ubicacion, 0) + cantidad
        
        # Preparar datos para Chart.js
        por_tipo = {
            'labels': list(tipos_count.keys()),
            'data': list(tipos_count.values())
        }
        
        por_ubicacion = {
            'labels': list(ubicaciones_count.keys()),
            'data': list(ubicaciones_count.values())
        }
        
        return jsonify({
            'por_tipo': por_tipo,
            'por_ubicacion': por_ubicacion
        })
        
    except Exception as e:
        print(f"Error en api_graficos: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/deposito/reportes')
def deposito_reportes():
    """Página de reportes del depósito"""
    return render_template('deposito/reportes_moderno.html')

@app.route('/api/reporte/stock-general')
def api_reporte_stock_general():
    """API para generar reporte general de stock"""
    try:
        stock = cargar_stock()
        umbrales = cargar_umbrales()
        
        reporte = []
        total_productos = 0
        total_cajas = 0
        productos_criticos = 0
        
        for codigo, item in stock.items():
            cantidad = item.get('cantidad', 0)
            tipo_hilo = item.get('tipo', 'Algodón')
            formato = item.get('formato', 'cajas')
            
            # Obtener umbral
            umbral_bajo = umbrales.get(tipo_hilo, {}).get(formato, 10)
            umbral_critico = max(1, umbral_bajo // 2)
            
            # Determinar estado
            if cantidad <= umbral_critico:
                estado = 'Crítico'
                estado_color = 'danger'
                productos_criticos += 1
            elif cantidad <= umbral_bajo:
                estado = 'Bajo'
                estado_color = 'warning'
            else:
                estado = 'Normal'
                estado_color = 'success'
            
            # Calcular días en stock
            fecha_ingreso = item.get('fecha_ingreso', '')
            dias_stock = 0
            if fecha_ingreso:
                try:
                    fecha_ing = datetime.fromisoformat(fecha_ingreso.replace('Z', '+00:00'))
                    dias_stock = (datetime.now() - fecha_ing).days
                except:
                    dias_stock = 0
            
            producto_reporte = {
                'codigo': codigo,
                'tipo': item.get('tipo', ''),
                'titulo': item.get('titulo', ''),
                'caracteristica': item.get('caracteristica', ''),
                'color': item.get('color', ''),
                'cantidad': cantidad,
                'formato': formato,
                'ubicacion': item.get('ubicacion', ''),
                'proveedor': item.get('proveedor', ''),
                'lote': item.get('lote', ''),
                'fecha_ingreso': item.get('fecha_ingreso', ''),
                'dias_stock': dias_stock,
                'estado': estado,
                'estado_color': estado_color,
                'umbral_bajo': umbral_bajo,
                'umbral_critico': umbral_critico
            }
            
            reporte.append(producto_reporte)
            total_productos += 1
            total_cajas += cantidad
        
        # Ordenar por estado (críticos primero) y luego por tipo
        reporte.sort(key=lambda x: (x['estado'] != 'Crítico', x['estado'] != 'Bajo', x['tipo'], x['titulo']))
        
        resumen = {
            'total_productos': total_productos,
            'total_cajas': total_cajas,
            'productos_criticos': productos_criticos,
            'fecha_reporte': datetime.now().isoformat(),
            'productos': reporte
        }
        
        return jsonify(resumen)
        
    except Exception as e:
        print(f"Error en api_reporte_stock_general: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/test-stock')
def test_stock():
    """Página de test para debug"""
    return render_template('test_stock.html')

@app.route('/deposito/stock-debug')
def deposito_stock_debug():
    """Página de debug para stock"""
    return render_template('deposito/stock_debug.html')

@app.route('/deposito/stock-simple')
def deposito_stock_simple():
    """Página simple de stock"""
    return render_template('deposito/stock_simple.html')

@app.route('/deposito/stock')
def deposito_stock():
    """Página principal de stock del depósito"""
    return render_template('deposito/stock_clean.html')

@app.route('/deposito/ingreso')
def deposito_ingreso():
    """Página de ingreso de productos mejorada"""
    return render_template('deposito/ingreso_moderno.html',
                         catalogo=CATALOGO_DE_HILOS,
                         colores=LISTA_DE_COLORES,
                         formatos=LISTA_DE_FORMATOS,
                         ubicaciones=LISTA_DE_UBICACIONES,
                         proveedores=LISTA_DE_PROVEEDORES,
                         parametros_carga=PARAMETROS_CARGA_DEFAULT)

@app.route('/deposito/configuracion')
def deposito_configuracion():
    """Página de configuración del depósito"""
    umbrales = cargar_umbrales()
    return render_template('deposito/configuracion_moderno.html', 
                         umbrales=umbrales,
                         catalogo=CATALOGO_DE_HILOS,
                         umbrales_default=UMBRALES_STOCK_BAJO_DEFAULT)

# API endpoints para el módulo depósito
@app.route('/api/deposito/productos', methods=['GET'])
def api_deposito_obtener_productos():
    """API para obtener todos los productos del depósito"""
    print("🔍 API llamada - obteniendo productos...")
    stock = cargar_stock()
    print(f"📦 Stock cargado: {len(stock)} items")
    for key, item in stock.items():
        print(f"  - {key}: {item.get('tipo')} {item.get('titulo')}")
    return jsonify(stock)

@app.route('/api/deposito/producto/<codigo>', methods=['GET'])
def api_deposito_obtener_producto(codigo):
    """API para obtener un producto específico"""
    stock = cargar_stock()
    if codigo in stock:
        return jsonify(stock[codigo])
    return jsonify({'error': 'Producto no encontrado'}), 404

@app.route('/api/deposito/ingresar', methods=['POST'])
def api_deposito_ingresar_producto():
    """API para ingresar productos al depósito"""
    try:
        data = request.get_json()
        stock = cargar_stock()
        
        codigo = data.get('codigo')
        cantidad = int(data.get('cantidad', 0))
        
        if codigo in stock:
            stock[codigo]['cantidad'] += cantidad
            stock[codigo]['ultima_modificacion'] = datetime.now().isoformat()
        else:
            stock[codigo] = {
                'descripcion': data.get('descripcion', ''),
                'cantidad': cantidad,
                'precio_unitario': float(data.get('precio_unitario', 0)),
                'categoria': data.get('categoria', ''),
                'ubicacion': data.get('ubicacion', ''),
                'fecha_creacion': datetime.now().isoformat(),
                'ultima_modificacion': datetime.now().isoformat()
            }
        
        guardar_stock(stock)
        return jsonify({'success': True, 'message': 'Producto ingresado correctamente'})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/deposito/producto/<codigo>', methods=['PUT'])
def api_deposito_actualizar_producto(codigo):
    """API para actualizar un producto específico"""
    try:
        data = request.get_json()
        stock = cargar_stock()
        
        if codigo not in stock:
            return jsonify({'error': 'Producto no encontrado'}), 404
        
        # Actualizar los campos proporcionados
        for key, value in data.items():
            if key in ['cantidad', 'precio_unitario']:
                stock[codigo][key] = float(value) if value is not None else stock[codigo].get(key, 0)
            else:
                stock[codigo][key] = value
        
        stock[codigo]['ultima_modificacion'] = datetime.now().isoformat()
        
        guardar_stock(stock)
        return jsonify({'success': True, 'message': 'Producto actualizado correctamente', 'producto': stock[codigo]})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/deposito/producto/<codigo>', methods=['DELETE'])
def api_deposito_eliminar_producto(codigo):
    """API para eliminar un producto específico"""
    try:
        stock = cargar_stock()
        
        if codigo not in stock:
            return jsonify({'error': 'Producto no encontrado'}), 404
        
        # Guardar info del producto antes de eliminarlo para el log
        producto_eliminado = stock[codigo].copy()
        
        # Eliminar el producto
        del stock[codigo]
        
        guardar_stock(stock)
        
        print(f"🗑️ Producto eliminado: {codigo} - {producto_eliminado.get('tipo', '')} {producto_eliminado.get('titulo', '')}")
        
        return jsonify({'success': True, 'message': 'Producto eliminado correctamente'})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/deposito/egresar', methods=['POST'])
def api_deposito_egresar_producto():
    """API para egresar productos del depósito"""
    try:
        data = request.get_json()
        stock = cargar_stock()
        
        codigo = data.get('codigo')
        cantidad = int(data.get('cantidad', 0))
        
        if codigo not in stock:
            return jsonify({'success': False, 'error': 'Producto no encontrado'}), 404
        
        if stock[codigo]['cantidad'] < cantidad:
            return jsonify({'success': False, 'error': 'Stock insuficiente'}), 400
        
        stock[codigo]['cantidad'] -= cantidad
        stock[codigo]['ultima_modificacion'] = datetime.now().isoformat()
        
        guardar_stock(stock)
        return jsonify({'success': True, 'message': 'Egreso registrado correctamente'})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

# =====================================
# APIS PARA DATOS AUXILIARES
# =====================================

@app.route('/api/catalogo')
def api_catalogo():
    """API para obtener el catálogo completo de hilos"""
    return jsonify(CATALOGO_DE_HILOS)

@app.route('/api/tipos-hilo')
def api_tipos_hilo():
    """API para obtener los tipos de hilo disponibles"""
    return jsonify(list(CATALOGO_DE_HILOS.keys()))

@app.route('/api/titulos/<tipo_hilo>')
def api_titulos_hilo(tipo_hilo):
    """API para obtener títulos de un tipo de hilo específico"""
    titulos = obtener_titulos(tipo_hilo)
    return jsonify(titulos)

@app.route('/api/caracteristicas/<tipo_hilo>/<titulo>')
def api_caracteristicas_hilo(tipo_hilo, titulo):
    """API para obtener características de un hilo específico"""
    caracteristicas = obtener_caracteristicas(tipo_hilo, titulo)
    return jsonify(caracteristicas)

@app.route('/api/colores')
def api_colores():
    """API para obtener la lista de colores disponibles"""
    return jsonify(LISTA_DE_COLORES)

@app.route('/api/umbrales', methods=['GET'])
def api_umbrales_get():
    """API para obtener los umbrales de stock configurados"""
    umbrales = cargar_umbrales()
    return jsonify(umbrales)

@app.route('/api/umbrales', methods=['POST'])
def api_umbrales_post():
    """API para actualizar los umbrales de stock"""
    try:
        data = request.get_json()
        guardar_umbrales(data)
        return jsonify({'success': True, 'message': 'Umbrales actualizados correctamente'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/deposito/umbrales', methods=['GET', 'POST'])
def api_deposito_umbrales():
    """API para gestionar umbrales específicos del depósito"""
    if request.method == 'GET':
        umbrales = cargar_umbrales()
        return jsonify(umbrales)
    else:
        try:
            data = request.get_json()
            guardar_umbrales(data)
            return jsonify({'success': True, 'message': 'Umbrales del depósito actualizados'})
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/deposito/stock/critico')
def api_stock_critico():
    """API para obtener productos con stock crítico"""
    stock = cargar_stock()
    umbrales = cargar_umbrales()
    productos_criticos = []
    
    for codigo, item in stock.items():
        cantidad = item.get('cantidad', 0)
        tipo_hilo = item.get('tipo', 'Algodón')  # Valor por defecto
        formato = item.get('formato', 'cajas')   # Valor por defecto
        
        umbral = umbrales.get(tipo_hilo, {}).get(formato, 0)
        
        if cantidad <= umbral:
            productos_criticos.append({
                'codigo': codigo,
                'descripcion': item.get('descripcion', ''),
                'cantidad': cantidad,
                'umbral': umbral,
                'tipo': tipo_hilo,
                'formato': formato
            })
    
    return jsonify(productos_criticos)

@app.route('/api/deposito/agregar-hilo', methods=['POST'])
def api_agregar_hilo():
    """API para agregar nuevo hilo al stock con formato específico del depósito"""
    try:
        data = request.get_json()
        stock = cargar_stock()
        
        # Generar código único basado en los datos del hilo
        tipo = data.get('tipo_hilado')
        titulo = data.get('titulo')
        caracteristica = data.get('caracteristica')
        color = data.get('color')
        lote = data.get('lote')
        formato = data.get('formato')
        ubicacion = data.get('ubicacion')
        proveedor = data.get('proveedor')
        
        if not all([tipo, titulo, caracteristica, color, lote, formato, ubicacion, proveedor]):
            return jsonify({'success': False, 'error': 'Complete todos los campos obligatorios'}), 400
        
        # Generar clave única
        codigo = f"{tipo}_{titulo}_{caracteristica}_{color}_{lote}_{ubicacion}".replace(' ', '_').replace('&', 'y')
        
        # Crear item
        item = {
            'tipo': tipo,
            'titulo': titulo,
            'caracteristica': caracteristica,
            'color': color,
            'formato': formato,
            'lote': lote,
            'ubicacion': ubicacion,
            'proveedor': proveedor,
            'fecha_ingreso': datetime.now().isoformat(),
            'ultima_modificacion': datetime.now().isoformat()
        }
        
        # Agregar campos específicos según formato
        if formato == "cajas":
            item.update({
                'cantidad': int(data.get('cantidad_cajas', 0)),
                'kilos_por_caja': float(data.get('kilos_por_caja', 0)),
                'conos_por_caja': int(data.get('conos_por_caja', 0)),
                'descripcion_cono': data.get('descripcion_cono', '')
            })
        elif formato == "Palletizado":
            item.update({
                'cantidad': int(data.get('cantidad_pallets', 0)),
                'kilos_por_pallet': float(data.get('kilos_por_pallet', 0)),
                'conos_por_pallet': int(data.get('conos_por_pallet', 0)),
                'descripcion_cono': data.get('descripcion_cono', '')
            })
        
        # Verificar si ya existe y sumar cantidades
        if codigo in stock:
            stock[codigo]['cantidad'] += item['cantidad']
            stock[codigo]['ultima_modificacion'] = datetime.now().isoformat()
        else:
            stock[codigo] = item
        
        guardar_stock(stock)
        return jsonify({'success': True, 'message': 'Hilo agregado correctamente', 'codigo': codigo})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/movimientos', methods=['GET'])
def api_movimientos():
    """API para obtener historial de movimientos"""
    tipo = request.args.get('tipo', '')
    fecha = request.args.get('fecha', '')
    limit = request.args.get('limit', None)
    
    # Por ahora simulamos datos de movimientos basados en el stock actual
    stock = cargar_stock()
    movimientos = []
    
    for codigo, item in stock.items():
        if tipo == 'ingreso':
            movimiento = {
                'codigo': codigo,
                'tipo': item.get('tipo', ''),
                'titulo': item.get('titulo', ''),
                'caracteristica': item.get('caracteristica', ''),
                'color': item.get('color', ''),
                'cantidad': item.get('cantidad', 0),
                'kg_total': item.get('cantidad', 0) * item.get('kilos_por_caja', 25),
                'fecha': item.get('fecha_ingreso', datetime.now().isoformat())
            }
            
            # Filtrar por fecha si se especifica
            if fecha:
                fecha_mov = movimiento['fecha'][:10]  # Solo la parte de fecha
                if fecha_mov != fecha:
                    continue
                    
            movimientos.append(movimiento)
    
    # Ordenar por fecha descendente
    movimientos.sort(key=lambda x: x['fecha'], reverse=True)
    
    # Aplicar límite si se especifica
    if limit:
        try:
            limit = int(limit)
            movimientos = movimientos[:limit]
        except ValueError:
            pass
    
    return jsonify(movimientos)

@app.route('/api/proveedores', methods=['GET'])
def api_proveedores():
    """API para obtener lista de proveedores"""
    return jsonify(LISTA_DE_PROVEEDORES)

@app.route('/api/lotes-existentes', methods=['GET'])
def api_lotes_existentes():
    """API para obtener lotes existentes de un hilado específico"""
    tipo_hilado = request.args.get('tipo_hilado')
    titulo = request.args.get('titulo')
    caracteristica = request.args.get('caracteristica')
    color = request.args.get('color')
    
    if not all([tipo_hilado, titulo, caracteristica, color]):
        return jsonify({'lotes': []})
    
    stock = cargar_stock()
    lotes_existentes = []
    
    for codigo, producto in stock.items():
        if (producto.get('tipo') == tipo_hilado and
            producto.get('titulo') == titulo and
            producto.get('caracteristica') == caracteristica and
            producto.get('color') == color):
            lotes_existentes.append({
                'lote': producto.get('lote'),
                'codigo': codigo,
                'cantidad_total': producto.get('cantidad', 0)
            })
    
    return jsonify({'lotes': lotes_existentes})

# =====================================
# MÓDULO TEJEDURÍA
# =====================================

@app.route('/tejeduria')
def tejeduria_dashboard():
    """Dashboard del módulo tejeduría"""
    return render_template('tejeduria/dashboard.html')

# =====================================
# MÓDULO MECÁNICA
# =====================================

@app.route('/mecanica')
def mecanica_dashboard():
    """Dashboard del módulo mecánica"""
    return render_template('mecanica/dashboard.html')

# =====================================
# MÓDULO GERENCIA
# =====================================

@app.route('/gerencia')
def gerencia_dashboard():
    """Dashboard del módulo gerencia"""
    return render_template('gerencia/dashboard.html')

# =====================================
# MANEJO DE ERRORES
# =====================================

@app.errorhandler(404)
def page_not_found(e):
    return f"<h1>Página no encontrada</h1><p>La URL solicitada no existe.</p><a href='/'>Volver al inicio</a>", 404

@app.errorhandler(500)
def internal_server_error(e):
    return f"<h1>Error interno del servidor</h1><p>Ha ocurrido un error interno.</p><a href='/'>Volver al inicio</a>", 500

# =====================================
# INICIALIZACIÓN
# =====================================

if __name__ == '__main__':
    try:
        print("🚀 Iniciando servidor...")
        verificar_archivos_datos()
        print("✅ Archivos de datos verificados")
        
        # Configuración para desarrollo vs producción
        import os
        debug_mode = os.environ.get('FLASK_ENV') != 'production'
        port = int(os.environ.get('PORT', 5000))
        
        if debug_mode:
            print("🔧 Modo desarrollo - http://localhost:5000")
        else:
            print(f"🌐 Modo producción - Puerto {port}")
            
        app.run(debug=debug_mode, host='0.0.0.0', port=port)
            
    except Exception as e:
        print(f"❌ Error al iniciar servidor: {e}")
        import traceback
        traceback.print_exc()
        if os.environ.get('FLASK_ENV') != 'production':
            input("Presiona Enter para cerrar...")
