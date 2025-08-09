from flask import Flask, render_template, request, jsonify, redirect, url_for
import json
import os
from datetime import datetime

app = Flask(__name__)

# Configuración básica
DATA_DIR = 'data'
STOCK_FILE = os.path.join(DATA_DIR, 'stock.json')

def cargar_stock():
    try:
        with open(STOCK_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

@app.route('/')
def index():
    return redirect(url_for('deposito_dashboard_view'))

@app.route('/deposito/dashboard')
def deposito_dashboard_view():
    """Dashboard simple de prueba"""
    stock = cargar_stock()
    estadisticas = {
        'total_productos': len(stock),
        'productos_criticos': 0,
        'valor_total_stock': 0,
        'productos_sin_stock': 0
    }
    return render_template('deposito/dashboard_moderno.html', estadisticas=estadisticas)

@app.route('/api/estadisticas')
def api_estadisticas():
    """API simple para estadísticas"""
    stock = cargar_stock()
    return jsonify({
        'total_productos': len(stock),
        'total_kilos': 1000,  # Valor fijo de prueba
        'productos_activos': len(stock),
        'ubicaciones': 5,
        'stock_critico': 2,
        'stock_bajo': 3,
        'stock_normal': len(stock) - 5,
        'stock_exceso': 0
    })

@app.route('/api/graficos')
def api_graficos():
    """API simple para gráficos"""
    return jsonify({
        'por_tipo': {
            'labels': ['Algodón', 'Poliéster'],
            'data': [80, 20]
        },
        'por_ubicacion': {
            'labels': ['Depósito Principal', 'Depósito Auxiliar'],
            'data': [600, 400]
        }
    })

@app.route('/api/movimientos')
def api_movimientos():
    """API simple para movimientos"""
    return jsonify([
        {
            'fecha': '2025-08-09',
            'tipo': 'ingreso',
            'tipo_hilado': 'Algodón',
            'titulo': '24/1',
            'cantidad': 180,
            'formato': 'cajas',
            'kg_total': 4500,
            'ubicacion': 'deposito de descarga'
        }
    ])

if __name__ == '__main__':
    print("🚀 Iniciando servidor simple...")
    try:
        app.run(debug=True, host='127.0.0.1', port=5000)
    except Exception as e:
        print(f"❌ Error: {e}")
        input("Presiona Enter para cerrar...")
