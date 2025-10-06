# Ejemplo de uso del Bot CH Farina
# Este archivo muestra como interactuar con el bot programaticamente

import requests
import json

# URL del bot (cambiar si es necesario)
BOT_URL = "http://localhost:5000/test"

def enviar_mensaje(mensaje, sender="test_user"):
    """Envia un mensaje al bot y devuelve la respuesta"""
    try:
        data = {
            "message": mensaje,
            "sender": sender
        }
        
        response = requests.post(BOT_URL, json=data)
        
        if response.status_code == 200:
            return response.json()["response"]
        else:
            return f"Error: {response.status_code}"
            
    except Exception as e:
        return f"Error de conexion: {str(e)}"

def simular_conversacion():
    """Simula una conversacion completa con el bot"""
    
    print("=== Simulacion de Conversacion con Bot CH Farina ===\n")
    
    # Secuencia de mensajes tipicos
    mensajes = [
        "hola",
        "norte", 
        "menu",
        "1",
        "pepperoni grande",
        "confirmar",
        "efectivo"
    ]
    
    for i, mensaje in enumerate(mensajes, 1):
        print(f"Usuario: {mensaje}")
        respuesta = enviar_mensaje(mensaje)
        print(f"Bot: {respuesta}\n")
        
        # Pausa para ver la respuesta
        input("Presiona Enter para continuar...")

def probar_funciones_individuales():
    """Prueba funciones especificas del bot"""
    
    print("=== Pruebas Individuales ===\n")
    
    # Prueba de saludo
    print("1. Prueba de saludo:")
    respuesta = enviar_mensaje("hola")
    print(f"Respuesta: {respuesta}\n")
    
    # Prueba de menu
    print("2. Prueba de menu:")
    respuesta = enviar_mensaje("menu")
    print(f"Respuesta: {respuesta}\n")
    
    # Prueba de categoria
    print("3. Prueba de categoria pizzas:")
    respuesta = enviar_mensaje("1")
    print(f"Respuesta: {respuesta}\n")
    
    # Prueba de producto
    print("4. Prueba de producto:")
    respuesta = enviar_mensaje("pepperoni")
    print(f"Respuesta: {respuesta}\n")

def verificar_estado_bot():
    """Verifica si el bot esta funcionando"""
    try:
        response = requests.get(BOT_URL)
        if response.status_code == 200:
            print("✅ Bot esta funcionando correctamente")
            return True
        else:
            print(f"❌ Bot responde con error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Bot no esta disponible: {str(e)}")
        return False

if __name__ == "__main__":
    print("Ejemplo de uso del Bot CH Farina")
    print("Asegurate de que el bot este ejecutandose en http://localhost:5000")
    print()
    
    # Verificar que el bot este funcionando
    if not verificar_estado_bot():
        print("Por favor ejecuta primero: python codigooooo.py")
        exit(1)
    
    print("Selecciona una opcion:")
    print("1. Simular conversacion completa")
    print("2. Probar funciones individuales")
    print("3. Solo verificar estado")
    
    opcion = input("Ingresa tu opcion (1-3): ")
    
    if opcion == "1":
        simular_conversacion()
    elif opcion == "2":
        probar_funciones_individuales()
    elif opcion == "3":
        print("Estado verificado.")
    else:
        print("Opcion invalida.")
