import datetime
from database import DatabaseManager

class BusinessValidator:
    def __init__(self, db_manager):
        self.db_manager = db_manager
        
        # Horarios de atención
        self.horario_apertura = 9  # 9:00 AM
        self.horario_cierre = 23   # 11:00 PM
        
        # Límites de pedidos
        self.max_productos_por_pedido = 10
        self.max_productos_por_item = 5
        self.monto_minimo_pedido = 5.0
    
    def esta_abierto(self):
        """Verifica si el restaurante está abierto"""
        hora_actual = datetime.datetime.now().hour
        dia_actual = datetime.datetime.now().weekday()  # 0=Lunes, 6=Domingo
        
        # Abierto de Lunes a Domingo de 9 AM a 11 PM
        return self.horario_apertura <= hora_actual < self.horario_cierre
    
    def validar_pedido(self, pedido):
        """Valida que un pedido sea válido"""
        if not pedido:
            return False, "No hay productos en el pedido"
        
        if len(pedido) > self.max_productos_por_pedido:
            return False, f"Máximo {self.max_productos_por_pedido} productos por pedido"
        
        total = 0
        for item in pedido:
            if len(item) < 3:
                return False, "Datos de producto incompletos"
            
            producto, tamano, precio = item[:3]
            total += precio
            
            # Verificar stock
            categoria = self._detectar_categoria(producto)
            if categoria:
                stock = self.db_manager.check_stock(categoria, producto)
                if stock <= 0:
                    return False, f"No hay stock de {producto}"
        
        if total < self.monto_minimo_pedido:
            return False, f"Monto mínimo de pedido: ${self.monto_minimo_pedido}"
        
        return True, "Pedido válido"
    
    def validar_metodo_pago(self, metodo):
        """Valida que el método de pago sea válido"""
        metodos_validos = ["efectivo", "transferencia", "tarjeta"]
        return metodo.lower() in metodos_validos
    
    def validar_zona(self, zona):
        """Valida que la zona sea válida"""
        zonas_validas = ["norte", "sur", "valle", "cumbayá", "tumbaco"]
        return zona.lower() in zonas_validas
    
    def validar_tamano(self, categoria, tamano):
        """Valida que el tamaño sea válido para la categoría"""
        tamanos_validos = {
            "pizzas": ["personal", "mediana", "grande"],
            "ensaladas": ["personal", "mediana", "familiar"],
            "pastas": ["personal", "mediana"],
            "postres": ["individual"],
            "bebidas": ["500ml", "1L"]
        }
        
        return tamano.lower() in tamanos_validos.get(categoria, [])
    
    def calcular_tiempo_estimado(self, pedido):
        """Calcula el tiempo estimado de preparación"""
        tiempo_base = 15  # 15 minutos base
        
        # Tiempo adicional por producto
        tiempo_por_producto = {
            "pizzas": 10,
            "pastas": 8,
            "ensaladas": 5,
            "postres": 3,
            "bebidas": 2
        }
        
        tiempo_total = tiempo_base
        for item in pedido:
            producto = item[0]
            categoria = self._detectar_categoria(producto)
            if categoria:
                tiempo_total += tiempo_por_producto.get(categoria, 5)
        
        return min(tiempo_total, 60)  # Máximo 60 minutos
    
    def _detectar_categoria(self, producto):
        """Detecta la categoría de un producto"""
        menu = {
            "pizzas": ["Pepperoni", "Hawaiana", "Carbonara", "Suprema"],
            "ensaladas": ["César", "Mixta", "Griega"],
            "pastas": ["Boloñesa", "Carbonara", "Alfredo"],
            "postres": ["Tiramisú", "Cheesecake", "Brownie"],
            "bebidas": ["Coca-Cola", "Agua", "Jugo natural"]
        }
        
        for categoria, productos in menu.items():
            if producto in productos:
                return categoria
        return None
    
    def obtener_mensaje_horario(self):
        """Obtiene mensaje según el horario"""
        if not self.esta_abierto():
            hora_actual = datetime.datetime.now().hour
            if hora_actual < self.horario_apertura:
                return f"Estamos cerrados. Abrimos a las {self.horario_apertura}:00 AM"
            else:
                return f"Estamos cerrados. Abrimos mañana a las {self.horario_apertura}:00 AM"
        return None
    
    def procesar_confirmacion_pedido(self, phone_number, pedido, metodo_pago):
        """Procesa la confirmación de un pedido"""
        # Validar pedido
        es_valido, mensaje = self.validar_pedido(pedido)
        if not es_valido:
            return False, mensaje
        
        # Validar método de pago
        if not self.validar_metodo_pago(metodo_pago):
            return False, "Método de pago no válido"
        
        # Calcular total
        total = sum(item[2] for item in pedido)
        
        # Calcular tiempo estimado
        tiempo_estimado = self.calcular_tiempo_estimado(pedido)
        
        # Guardar pedido
        try:
            pedido_id = self.db_manager.save_pedido(phone_number, pedido, total, metodo_pago)
            
            # Actualizar stock
            for item in pedido:
                producto = item[0]
                categoria = self._detectar_categoria(producto)
                if categoria:
                    self.db_manager.update_stock(categoria, producto, 1)
            
            mensaje_confirmacion = f"""
✅ Pedido confirmado!
📋 Número de pedido: #{pedido_id}
💰 Total: ${total}
⏰ Tiempo estimado: {tiempo_estimado} minutos
💳 Método de pago: {metodo_pago.title()}

Por favor envíe su ubicación para la entrega.
"""
            
            return True, mensaje_confirmacion
            
        except Exception as e:
            return False, f"Error al procesar el pedido: {str(e)}"
