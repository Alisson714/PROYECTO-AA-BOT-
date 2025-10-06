from flask import Flask, request, jsonify
import logging
from database import DatabaseManager
from business_logic import BusinessValidator

# Importar Twilio solo si está disponible
try:
    from twilio.twiml.messaging_response import MessagingResponse
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False
    print("AVISO: Twilio no esta instalado. Usando modo de prueba.")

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
zonas_redirigidas = {
    "sur": "0912345678",
    "valle": "0912345678",
    "cumbayá": "0912345678",
    "tumbaco": "0912345678"
}

# estado_usuario = {}  # Ya no se usa, ahora usamos base de datos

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

@app.route("/webhook", methods=['POST'])
def whatsapp():
    if TWILIO_AVAILABLE:
        resp = MessagingResponse()
        msg = resp.message()
    else:
        # Modo de prueba sin Twilio
        resp = None
        msg = {"body": ""}
    try:
        incoming_msg = request.values.get('Body', '')
        sender = request.values.get('From')
        
        # Validar entrada
        if not validar_entrada(incoming_msg):
            if TWILIO_AVAILABLE:
                msg.body("Por favor, envíe un mensaje válido.")
                return str(resp)
            else:
                return jsonify({"response": "Por favor, envíe un mensaje válido."})
        
        incoming_msg = incoming_msg.lower().strip()
        logger.info(f"Mensaje recibido de {sender}: {incoming_msg}")

        # Verificar horario de atención
        mensaje_horario = validator.obtener_mensaje_horario()
        if mensaje_horario:
            msg.body(f"🕒 {mensaje_horario}")
            return str(resp)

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
                        msg.body("Zona confirmada ✅. Escriba *menu* para ver opciones.")
                    else:
                        msg.body(f"Lo sentimos, se contactó con CH Farina {zona_actual.capitalize()}.\nSucursal más cercana:\n{z.capitalize()}: 0912345678\nSur: 0912345678\nCumbayá/Tumbaco: 0912345678")
                    return str(resp)
            if any(s in incoming_msg for s in saludos):
                msg.body("👋 Bienvenido a CH Farina Naciones Unidas.\n¿Desde qué sector nos escribe? (Norte, Sur, Valle, Cumbayá, Tumbaco)")
                return str(resp)

        if incoming_msg == "menu":
            msg.body("Menú:\n1.Pizzas\n2.Pastas\n3.Ensaladas\n4.Postres\n5.Bebidas\nEscriba número para ver.")
            return str(resp)

        categorias = {"1": "pizzas", "2": "pastas", "3": "ensaladas", "4": "postres", "5": "bebidas"}
        if incoming_msg in categorias:
            cat = categorias[incoming_msg]
            msg.body(mostrar_menu_categoria(cat))
            return str(resp)

        if estado_usuario["esperando_tamano"]:
            categoria, producto, precio = estado_usuario["esperando_tamano"]
            
            # Validar tamaño
            if validator.validar_tamano(categoria, incoming_msg):
                tamano_valido = incoming_msg
                estado_usuario["pedido"].append((producto, tamano_valido, precio))
                estado_usuario["esperando_tamano"] = None
                db_manager.save_user_state(sender, estado_usuario)
                
                total = sum([p[2] for p in estado_usuario['pedido']])
                msg.body(f"Añadido: {producto} ({tamano_valido}) - ${precio}\nTotal: ${total}\n¿Agregar más o *confirmar*?")
            else:
                msg.body(f"Indique tamaño válido para {producto} (Opciones: {', '.join(menu[categoria]['tamaños'])})")
            return str(resp)

        categoria, producto, tamano, precio = detectar_producto_y_tamano(incoming_msg)
        if categoria:
            # Verificar stock
            stock = db_manager.check_stock(categoria, producto)
            if stock <= 0:
                msg.body(f"❌ Lo sentimos, no hay stock de {producto}")
                return str(resp)
            
            if tamano:
                estado_usuario['pedido'].append((producto, tamano, precio))
                db_manager.save_user_state(sender, estado_usuario)
                total = sum([p[2] for p in estado_usuario['pedido']])
                msg.body(f"Añadido: {producto} ({tamano}) - ${precio}\nTotal: ${total}\n¿Agregar más o *confirmar*?")
            else:
                estado_usuario['esperando_tamano'] = (categoria, producto, precio)
                db_manager.save_user_state(sender, estado_usuario)
                msg.body(f"Indique tamaño para {producto} (Opciones: {', '.join(menu[categoria]['tamaños'])})")
            return str(resp)

        if incoming_msg in ["sí", "si"] or any(phrase in incoming_msg for phrase in ["agregar", "más", "otro", "algo más"]):
            msg.body("Menú:\n1.Pizzas\n2.Pastas\n3.Ensaladas\n4.Postres\n5.Bebidas\nEscriba número.")
            return str(resp)

        if "confirmar" in incoming_msg:
            pedido = estado_usuario['pedido']
            if not pedido:
                msg.body("No ha seleccionado ningún producto.")
            else:
                # Validar pedido completo
                es_valido, mensaje_validacion = validator.validar_pedido(pedido)
                if not es_valido:
                    msg.body(f"❌ {mensaje_validacion}")
                    return str(resp)
                
                resumen = "Pedido:\n"
                total = 0
                for item, tam, price in pedido:
                    resumen += f"{item} ({tam}) - ${price}\n"
                    total += price
                resumen += f"Total: ${total}\n¿Paga en *efectivo*, *transferencia* o *tarjeta*?"
                msg.body(resumen)
            return str(resp)

        if any(method in incoming_msg for method in ["efectivo", "transferencia", "tarjeta"]):
            metodo_pago = next(method for method in ["efectivo", "transferencia", "tarjeta"] if method in incoming_msg)
            
            # Procesar confirmación del pedido
            exito, mensaje = validator.procesar_confirmacion_pedido(
                sender, estado_usuario['pedido'], metodo_pago
            )
            
            if exito:
                msg.body(mensaje)
                # Limpiar estado del usuario
                estado_usuario['pedido'] = []
                estado_usuario['esperando_tamano'] = None
                db_manager.save_user_state(sender, estado_usuario)
            else:
                msg.body(f"❌ {mensaje}")
            
            return str(resp)

        msg.body("No entendí. Escriba *menu* para opciones.")
        return str(resp)

    except Exception as e:
        logger.error(f"Error procesando mensaje de {sender}: {str(e)}")
        msg.body("Lo siento, ocurrió un error. Por favor, intente nuevamente o escriba *menu* para ver las opciones.")
        return str(resp)

@app.route("/test", methods=['POST', 'GET'])
def test_bot():
    """Endpoint para probar el bot sin Twilio"""
    if request.method == 'GET':
        return """
        <h1>Bot CH Farina - Modo Prueba</h1>
        <p>Envia un POST con JSON: {"message": "tu mensaje", "sender": "tu_nombre"}</p>
        <form method="POST">
            <input type="text" name="message" placeholder="Escribe tu mensaje..." style="width: 300px; padding: 10px;">
            <input type="text" name="sender" placeholder="Tu nombre" value="test_user" style="width: 150px; padding: 10px;">
            <button type="submit" style="padding: 10px 20px;">Enviar</button>
        </form>
        <h3>Ejemplos de mensajes:</h3>
        <ul>
            <li>hola</li>
            <li>norte</li>
            <li>menu</li>
            <li>1</li>
            <li>pepperoni grande</li>
            <li>confirmar</li>
            <li>efectivo</li>
        </ul>
        """
    
    # Obtener datos del request
    if request.is_json:
        data = request.get_json()
        incoming_msg = data.get('message', '')
        sender = data.get('sender', 'test_user')
    else:
        incoming_msg = request.form.get('message', '')
        sender = request.form.get('sender', 'test_user')
    
    # Simular el webhook de Twilio
    request.values = type('obj', (object,), {'get': lambda x, y='': incoming_msg if x == 'Body' else sender if x == 'From' else y})()
    
    # Llamar a la función principal
    result = whatsapp()
    return result

if __name__ == "__main__":
    print("Bot CH Farina iniciado!")
    if TWILIO_AVAILABLE:
        print("Twilio disponible - Modo produccion")
        print("Webhook: http://localhost:5000/webhook")
    else:
        print("Twilio no disponible - Modo prueba")
        print("Prueba: http://localhost:5000/test")
    app.run(debug=True, host='0.0.0.0', port=5000)
