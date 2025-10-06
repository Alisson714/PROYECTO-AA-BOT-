from flask import Flask, request, jsonify
import logging
from database import DatabaseManager
from business_logic import BusinessValidator

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Inicializar base de datos y validador de negocio
db_manager = DatabaseManager()
validator = BusinessValidator(db_manager)

menu = {
    "pizzas": {
        "Pepperoni": 8,
        "Hawaiana": 8,
        "Carbonara": 9,
        "Suprema": 10,
        "tamaños": ["personal", "mediana", "grande"]
    },
    "ensaladas": {
        "César": 5,
        "Mixta": 6,
        "Griega": 7,
        "tamaños": ["personal", "mediana", "familiar"]
    },
    "pastas": {
        "Boloñesa": 7,
        "Carbonara": 7,
        "Alfredo": 8,
        "tamaños": ["personal", "mediana"]
    },
    "postres": {
        "Tiramisú": 4,
        "Cheesecake": 4,
        "Brownie": 3,
        "tamaños": ["individual"]
    },
    "bebidas": {
        "Coca-Cola": 2,
        "Agua": 1,
        "Jugo natural": 3,
        "tamaños": ["500ml", "1L"]
    }
}

zonas_disponibles = ["norte", "sur", "valle", "cumbayá", "tumbaco"]
zona_actual = "norte"

def validar_entrada(texto):
    """Valida que la entrada del usuario sea válida"""
    if not texto or not texto.strip():
        return False
    if len(texto.strip()) > 1000:
        return False
    return True

def mostrar_menu_categoria(categoria):
    """Muestra el menú de una categoría específica"""
    if categoria not in menu:
        return "Categoría no válida."
    
    texto = f"{categoria.capitalize()}:\n"
    for item, precio in menu[categoria].items():
        if item != "tamaños":
            texto += f"{item} ${precio}\n"
    return texto.strip()

def detectar_producto_y_tamano(texto):
    texto = texto.lower()
    for categoria, items in menu.items():
        for item, precio in items.items():
            if item.lower() in texto:
                for tam in items['tamaños']:
                    if tam in texto:
                        return categoria, item, tam, precio
                return categoria, item, None, precio
    return None, None, None, None

@app.route("/test", methods=['POST', 'GET'])
def test_bot():
    """Endpoint para probar el bot sin Twilio"""
    if request.method == 'GET':
        return """
        <h1>🤖 Bot de Prueba CH Farina</h1>
        <p>Envía un POST con JSON: {"message": "tu mensaje", "sender": "tu_nombre"}</p>
        <form method="POST">
            <input type="text" name="message" placeholder="Escribe tu mensaje..." style="width: 300px; padding: 10px;">
            <input type="text" name="sender" placeholder="Tu nombre" value="test_user" style="width: 150px; padding: 10px;">
            <button type="submit" style="padding: 10px 20px;">Enviar</button>
        </form>
        """
    
    try:
        # Obtener datos del request
        if request.is_json:
            data = request.get_json()
            incoming_msg = data.get('message', '')
            sender = data.get('sender', 'test_user')
        else:
            incoming_msg = request.form.get('message', '')
            sender = request.form.get('sender', 'test_user')
        
        # Validar entrada
        if not validar_entrada(incoming_msg):
            return jsonify({"response": "Por favor, envíe un mensaje válido."})
        
        incoming_msg = incoming_msg.lower().strip()
        logger.info(f"Mensaje recibido de {sender}: {incoming_msg}")

        # Verificar horario de atención
        mensaje_horario = validator.obtener_mensaje_horario()
        if mensaje_horario:
            return jsonify({"response": f"🕒 {mensaje_horario}"})

        # Obtener estado del usuario desde base de datos
        estado_usuario = db_manager.get_user_state(sender)
        if estado_usuario is None:
            estado_usuario = {"zona": None, "pedido": [], "esperando_tamano": None}
            db_manager.save_user_state(sender, estado_usuario)

        zona = estado_usuario['zona']
        saludos = ["hola", "buenas", "buenos días", "buenas tardes", "buenas noches", "quiero hacer un pedido"]

        if zona is None:
            for z in zonas_disponibles:
                if z in incoming_msg:
                    if z == zona_actual:
                        estado_usuario['zona'] = z
                        db_manager.save_user_state(sender, estado_usuario)
                        return jsonify({"response": "Zona confirmada ✅. Escriba *menu* para ver opciones."})
                    else:
                        return jsonify({"response": f"Lo sentimos, se contactó con CH Farina {zona_actual.capitalize()}.\nSucursal más cercana:\n{z.capitalize()}: 0912345678\nSur: 0912345678\nCumbayá/Tumbaco: 0912345678"})
            
            if any(s in incoming_msg for s in saludos):
                return jsonify({"response": "👋 Bienvenido a CH Farina Naciones Unidas.\n¿Desde qué sector nos escribe? (Norte, Sur, Valle, Cumbayá, Tumbaco)"})

        if incoming_msg == "menu":
            return jsonify({"response": "Menú:\n1.Pizzas\n2.Pastas\n3.Ensaladas\n4.Postres\n5.Bebidas\nEscriba número para ver."})

        categorias = {"1": "pizzas", "2": "pastas", "3": "ensaladas", "4": "postres", "5": "bebidas"}
        if incoming_msg in categorias:
            cat = categorias[incoming_msg]
            return jsonify({"response": mostrar_menu_categoria(cat)})

        if estado_usuario["esperando_tamano"]:
            categoria, producto, precio = estado_usuario["esperando_tamano"]
            
            # Validar tamaño
            if validator.validar_tamano(categoria, incoming_msg):
                tamano_valido = incoming_msg
                estado_usuario["pedido"].append((producto, tamano_valido, precio))
                estado_usuario["esperando_tamano"] = None
                db_manager.save_user_state(sender, estado_usuario)
                
                total = sum([p[2] for p in estado_usuario['pedido']])
                return jsonify({"response": f"Añadido: {producto} ({tamano_valido}) - ${precio}\nTotal: ${total}\n¿Agregar más o *confirmar*?"})
            else:
                return jsonify({"response": f"Indique tamaño válido para {producto} (Opciones: {', '.join(menu[categoria]['tamaños'])})"})

        categoria, producto, tamano, precio = detectar_producto_y_tamano(incoming_msg)
        if categoria:
            # Verificar stock
            stock = db_manager.check_stock(categoria, producto)
            if stock <= 0:
                return jsonify({"response": f"❌ Lo sentimos, no hay stock de {producto}"})
            
            if tamano:
                estado_usuario['pedido'].append((producto, tamano, precio))
                db_manager.save_user_state(sender, estado_usuario)
                total = sum([p[2] for p in estado_usuario['pedido']])
                return jsonify({"response": f"Añadido: {producto} ({tamano}) - ${precio}\nTotal: ${total}\n¿Agregar más o *confirmar*?"})
            else:
                estado_usuario['esperando_tamano'] = (categoria, producto, precio)
                db_manager.save_user_state(sender, estado_usuario)
                return jsonify({"response": f"Indique tamaño para {producto} (Opciones: {', '.join(menu[categoria]['tamaños'])})"})

        if incoming_msg in ["sí", "si"] or any(phrase in incoming_msg for phrase in ["agregar", "más", "otro", "algo más"]):
            return jsonify({"response": "Menú:\n1.Pizzas\n2.Pastas\n3.Ensaladas\n4.Postres\n5.Bebidas\nEscriba número."})

        if "confirmar" in incoming_msg:
            pedido = estado_usuario['pedido']
            if not pedido:
                return jsonify({"response": "No ha seleccionado ningún producto."})
            else:
                # Validar pedido completo
                es_valido, mensaje_validacion = validator.validar_pedido(pedido)
                if not es_valido:
                    return jsonify({"response": f"❌ {mensaje_validacion}"})
                
                resumen = "Pedido:\n"
                total = 0
                for item, tam, price in pedido:
                    resumen += f"{item} ({tam}) - ${price}\n"
                    total += price
                resumen += f"Total: ${total}\n¿Paga en *efectivo*, *transferencia* o *tarjeta*?"
                return jsonify({"response": resumen})

        if any(method in incoming_msg for method in ["efectivo", "transferencia", "tarjeta"]):
            metodo_pago = next(method for method in ["efectivo", "transferencia", "tarjeta"] if method in incoming_msg)
            
            # Procesar confirmación del pedido
            exito, mensaje = validator.procesar_confirmacion_pedido(
                sender, estado_usuario['pedido'], metodo_pago
            )
            
            if exito:
                # Limpiar estado del usuario
                estado_usuario['pedido'] = []
                estado_usuario['esperando_tamano'] = None
                db_manager.save_user_state(sender, estado_usuario)
                return jsonify({"response": mensaje})
            else:
                return jsonify({"response": f"❌ {mensaje}"})

        return jsonify({"response": "No entendí. Escriba *menu* para opciones."})

    except Exception as e:
        logger.error(f"Error procesando mensaje de {sender}: {str(e)}")
        return jsonify({"response": "Lo siento, ocurrió un error. Por favor, intente nuevamente o escriba *menu* para ver las opciones."})

@app.route("/pedidos", methods=['GET'])
def ver_pedidos():
    """Endpoint para ver pedidos pendientes"""
    pedidos = db_manager.get_pedidos_pendientes()
    return jsonify({"pedidos": pedidos})

@app.route("/inventario", methods=['GET'])
def ver_inventario():
    """Endpoint para ver inventario"""
    # Esto requeriría una función en database.py
    return jsonify({"message": "Función de inventario pendiente de implementar"})

if __name__ == "__main__":
    print("🤖 Bot de prueba iniciado!")
    print("🌐 Abre: http://localhost:5000/test")
    print("📊 Pedidos: http://localhost:5000/pedidos")
    app.run(debug=True, host='0.0.0.0', port=5000)
