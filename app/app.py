from flask import Flask, render_template, jsonify
import threading
import time
import math

app = Flask(__name__)

is_loading = False
load_thread = None

def calculate_primes(max_number):
    """Calcula números primos hasta max_number usando fuerza bruta."""
    primes = []
    for num in range(2, max_number):
        is_prime = True
        for i in range(2, int(math.sqrt(num)) + 1):
            if num % i == 0:
                is_prime = False
                break
        if is_prime:
            primes.append(num)
    return primes

def fibonacci_recursive(n):
    """Calcula Fibonacci de forma recursiva (muy ineficiente, consume mucho CPU)."""
    if n <= 1:
        return n
    return fibonacci_recursive(n-1) + fibonacci_recursive(n-2)

def cpu_intensive_task():
    """Tarea que consume mucho CPU continuamente."""
    global is_loading
    while is_loading:
        # Calcular números primos en lotes con verificación frecuente
        for batch_start in range(2, 50000, 1000):
            if not is_loading:
                break
            batch_end = batch_start + 1000
            for num in range(batch_start, min(batch_end, 50000)):
                if not is_loading:
                    break
                is_prime = True
                for i in range(2, int(math.sqrt(num)) + 1):
                    if num % i == 0:
                        is_prime = False
                        break
        
        # Calcular Fibonacci recursivo con verificación
        for i in range(30):
            if not is_loading:
                break
            fibonacci_recursive(i)
        
        # Operaciones matemáticas intensivas con verificación
        step = 1000000
        for j in range(0, 10000000, step):
            if not is_loading:
                break
            for i in range(j, min(j+step, 10000000)):
                _ = math.sqrt(i) * math.sin(i) * math.cos(i)
        
        time.sleep(0.1)

@app.route('/')
def index():
    """Página principal con interfaz HTML."""
    return render_template('index.html')

@app.route('/start_load')
def start_load():
    """Inicia la carga intensiva de CPU."""
    global is_loading, load_thread
    
    if not is_loading:
        is_loading = True
        load_thread = threading.Thread(target=cpu_intensive_task, daemon=True)
        load_thread.start()
        return jsonify({
            'status': 'success',
            'message': 'Carga de CPU iniciada',
            'loading': True
        })
    else:
        return jsonify({
            'status': 'info',
            'message': 'La carga ya está activa',
            'loading': True
        })

@app.route('/stop_load')
def stop_load():
    """Detiene la carga intensiva de CPU."""
    global is_loading
    is_loading = False
    return jsonify({
        'status': 'success',
        'message': 'Carga de CPU detenida',
        'loading': False
    })

@app.route('/status')
def status():
    """Retorna el estado actual de la carga."""
    return jsonify({
        'loading': is_loading
    })

@app.route('/health')
def health():
    """Endpoint de health check."""
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80, debug=False)
