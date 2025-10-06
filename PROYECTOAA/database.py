import sqlite3
import json
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_name="restaurant_bot.db"):
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        """Inicializa la base de datos y crea las tablas necesarias"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Tabla para estados de usuarios
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_states (
                phone_number TEXT PRIMARY KEY,
                zona TEXT,
                pedido TEXT,
                esperando_tamano TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabla para pedidos completados
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pedidos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone_number TEXT,
                pedido_data TEXT,
                total REAL,
                metodo_pago TEXT,
                estado TEXT DEFAULT 'preparando',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabla para inventario
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS inventario (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                categoria TEXT,
                producto TEXT,
                stock INTEGER,
                precio REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Inicializar inventario si está vacío
        self.init_inventario()
    
    def init_inventario(self):
        """Inicializa el inventario con productos del menú"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Verificar si ya hay productos
        cursor.execute("SELECT COUNT(*) FROM inventario")
        count = cursor.fetchone()[0]
        
        if count == 0:
            # Insertar productos del menú
            productos = [
                # Pizzas
                ("pizzas", "Pepperoni", 50, 8),
                ("pizzas", "Hawaiana", 30, 8),
                ("pizzas", "Carbonara", 25, 9),
                ("pizzas", "Suprema", 20, 10),
                # Ensaladas
                ("ensaladas", "César", 20, 5),
                ("ensaladas", "Mixta", 15, 6),
                ("ensaladas", "Griega", 10, 7),
                # Pastas
                ("pastas", "Boloñesa", 30, 7),
                ("pastas", "Carbonara", 25, 7),
                ("pastas", "Alfredo", 20, 8),
                # Postres
                ("postres", "Tiramisú", 15, 4),
                ("postres", "Cheesecake", 15, 4),
                ("postres", "Brownie", 20, 3),
                # Bebidas
                ("bebidas", "Coca-Cola", 100, 2),
                ("bebidas", "Agua", 100, 1),
                ("bebidas", "Jugo natural", 30, 3),
            ]
            
            cursor.executemany(
                "INSERT INTO inventario (categoria, producto, stock, precio) VALUES (?, ?, ?, ?)",
                productos
            )
            
            conn.commit()
        
        conn.close()
    
    def get_user_state(self, phone_number):
        """Obtiene el estado de un usuario"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT zona, pedido, esperando_tamano FROM user_states WHERE phone_number = ?",
            (phone_number,)
        )
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            zona, pedido_str, esperando_tamano_str = result
            pedido = json.loads(pedido_str) if pedido_str else []
            esperando_tamano = json.loads(esperando_tamano_str) if esperando_tamano_str else None
            return {
                "zona": zona,
                "pedido": pedido,
                "esperando_tamano": esperando_tamano
            }
        return None
    
    def save_user_state(self, phone_number, state):
        """Guarda el estado de un usuario"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        pedido_str = json.dumps(state.get("pedido", []))
        esperando_tamano_str = json.dumps(state.get("esperando_tamano")) if state.get("esperando_tamano") else None
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_states 
            (phone_number, zona, pedido, esperando_tamano, updated_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        ''', (phone_number, state.get("zona"), pedido_str, esperando_tamano_str))
        
        conn.commit()
        conn.close()
    
    def save_pedido(self, phone_number, pedido_data, total, metodo_pago):
        """Guarda un pedido completado"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO pedidos (phone_number, pedido_data, total, metodo_pago)
            VALUES (?, ?, ?, ?)
        ''', (phone_number, json.dumps(pedido_data), total, metodo_pago))
        
        pedido_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return pedido_id
    
    def check_stock(self, categoria, producto):
        """Verifica si hay stock de un producto"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT stock FROM inventario WHERE categoria = ? AND producto = ?",
            (categoria, producto)
        )
        
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else 0
    
    def update_stock(self, categoria, producto, cantidad):
        """Actualiza el stock de un producto"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE inventario 
            SET stock = stock - ?, updated_at = CURRENT_TIMESTAMP
            WHERE categoria = ? AND producto = ?
        ''', (cantidad, categoria, producto))
        
        conn.commit()
        conn.close()
    
    def get_pedidos_pendientes(self):
        """Obtiene pedidos pendientes para la cocina"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, phone_number, pedido_data, total, created_at
            FROM pedidos 
            WHERE estado = 'preparando'
            ORDER BY created_at ASC
        ''')
        
        results = cursor.fetchall()
        conn.close()
        
        pedidos = []
        for row in results:
            pedidos.append({
                "id": row[0],
                "phone_number": row[1],
                "pedido_data": json.loads(row[2]),
                "total": row[3],
                "created_at": row[4]
            })
        
        return pedidos
