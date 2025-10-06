# RESPALDO DEL CODIGO ORIGINAL
# Este archivo contiene la version original del bot antes de las mejoras
# Fecha de respaldo: 2025

from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse

app = Flask(__name__)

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

estado_usuario = {}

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
    resp = MessagingResponse()
    msg = resp.message()
    try:
        incoming_msg = request.values.get('Body', '').lower()
        sender = request.values.get('From')
        print(f"Mensaje recibido de {sender}: {incoming_msg}")

        if sender not in estado_usuario:
            estado_usuario[sender] = {"zona": None, "pedido": [], "esperando_tamano": None}

        zona = estado_usuario[sender]['zona']
        saludos = ["hola", "buenas", "buenos días", "buenas tardes", "buenas noches", "quiero hacer un pedido"]

        if zona is None:
            for z in zonas_disponibles:
                if z in incoming_msg:
                    if z != zona_actual:
                        msg.body(f"Lo sentimos, se contactó con CH Farina {zona_actual.capitalize()}.\nSucursal más cercana:\n{z.capitalize()}: 0912345678\nSur: 0912345678\nCumbayá/Tumbaco: 0912345678")
                    else:
                        estado_usuario[sender]['zona'] = z
                        msg.body("Zona confirmada ✅. Escriba *menu* para ver opciones.")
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
            texto = f"{cat.capitalize()}:\n"
            for item, precio in menu[cat].items():
                if item != "tamaños":
                    texto += f"{item} ${precio}\n"
            msg.body(texto.strip())
            return str(resp)

        if estado_usuario[sender]["esperando_tamano"]:
            categoria, producto, precio = estado_usuario[sender]["esperando_tamano"]
            tamano_valido = None
            for tam in menu[categoria]["tamaños"]:
                if tam in incoming_msg:
                    tamano_valido = tam
                    break
            if tamano_valido:
                estado_usuario[sender]["pedido"].append((producto, tamano_valido, precio))
                estado_usuario[sender]["esperando_tamano"] = None
                total = sum([p[2] for p in estado_usuario[sender]['pedido']])
                msg.body(f"Añadido: {producto} ({tamano_valido}) - ${precio}\nTotal: ${total}\n¿Agregar más o *confirmar*?")
            else:
                msg.body(f"Indique tamaño válido para {producto} (Opciones: {', '.join(menu[categoria]['tamaños'])})")
            return str(resp)

        categoria, producto, tamano, precio = detectar_producto_y_tamano(incoming_msg)
        if categoria:
            if tamano:
                estado_usuario[sender]['pedido'].append((producto, tamano, precio))
                total = sum([p[2] for p in estado_usuario[sender]['pedido']])
                msg.body(f"Añadido: {producto} ({tamano}) - ${precio}\nTotal: ${total}\n¿Agregar más o *confirmar*?")
            else:
                estado_usuario[sender]['esperando_tamano'] = (categoria, producto, precio)
                msg.body(f"Indique tamaño para {producto} (Opciones: {', '.join(menu[categoria]['tamaños'])})")
            return str(resp)

        if incoming_msg in ["sí", "si", "agregar algo más"]:
            msg.body("Menú:\n1.Pizzas\n2.Pastas\n3.Ensaladas\n4.Postres\n5.Bebidas\nEscriba número.")
            return str(resp)

        if "confirmar" in incoming_msg:
            pedido = estado_usuario[sender]['pedido']
            if not pedido:
                msg.body("No ha seleccionado ningún producto.")
            else:
                resumen = "Pedido:\n"
                total = 0
                for item, tam, price in pedido:
                    resumen += f"{item} ({tam}) - ${price}\n"
                    total += price
                resumen += f"Total: ${total}\n¿Paga en *efectivo* o *transferencia*?"
                msg.body(resumen)
            return str(resp)

        if "efectivo" in incoming_msg or "transferencia" in incoming_msg:
            msg.body("Pedido confirmado. Está en preparación.\nPor favor envíe su ubicación.\nPronto el rider se comunicará.")
            estado_usuario[sender]['pedido'] = []
            return str(resp)

        msg.body("No entendí. Escriba *menu* para opciones.")
        return str(resp)

    except Exception as e:
        msg.body(f"Error interno: {str(e)}")
        return str(resp)

if __name__ == "__main__":
    app.run(debug=True)
