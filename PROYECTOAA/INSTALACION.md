# Guia de Instalacion - Bot CH Farina

## Requisitos del Sistema
- Python 3.8 o superior
- Windows 10/11 (probado en Windows)
- Conexion a internet (para instalar dependencias)

## Paso 1: Instalar Python
Si no tienes Python instalado:
1. Ve a https://www.python.org/downloads/
2. Descarga Python 3.12
3. Instala con "Add Python to PATH" marcado

## Paso 2: Instalar Dependencias

### Opcion A: Instalacion Basica (Solo Flask)
```bash
pip install flask requests
```

### Opcion B: Instalacion Completa (Con Twilio)
```bash
pip install -r requirements.txt
```

### Opcion C: Instalacion Manual
```bash
pip install flask==2.3.3
pip install requests==2.32.5
# Para Twilio (opcional):
pip install twilio
```

## Paso 3: Ejecutar el Bot

### Modo Prueba (Sin Twilio)
```bash
python codigooooo.py
```
Luego abre: http://localhost:5000/test

### Modo Produccion (Con Twilio)
```bash
python codigooooo.py
```
Webhook: http://localhost:5000/webhook

## Solucion de Problemas

### Error: "No module named 'flask'"
```bash
pip install flask
```

### Error: "No module named 'twilio'"
```bash
pip install twilio
```
Si falla por rutas largas en Windows, el bot funciona sin Twilio.

### Error de Emojis en Windows
El bot esta configurado para funcionar sin emojis en Windows.

### Error de Base de Datos
```bash
# Eliminar base de datos corrupta
del restaurant_bot.db
python codigooooo.py
```

## Estructura de Archivos
```
PROYECTOAA/
├── codigooooo.py          # Bot principal
├── database.py            # Base de datos SQLite
├── business_logic.py      # Validaciones de negocio
├── config.py              # Configuracion
├── requirements.txt       # Dependencias completas
├── requirements_simple.txt # Solo Flask
├── bot_test.py           # Version de prueba separada
├── README.md             # Documentacion completa
├── INSTALACION.md        # Esta guia
└── restaurant_bot.db     # Base de datos (se crea automaticamente)
```

## URLs del Bot
- **Prueba**: http://localhost:5000/test
- **Webhook**: http://localhost:5000/webhook
- **Pedidos**: http://localhost:5000/pedidos (si implementado)

## Configuracion de Twilio (Opcional)
1. Crear cuenta en https://www.twilio.com/
2. Obtener Account SID y Auth Token
3. Configurar webhook URL: http://tu-servidor.com/webhook
4. El bot detecta automaticamente si Twilio esta disponible

## Soporte
Si tienes problemas:
1. Verifica que Python este instalado correctamente
2. Instala las dependencias paso a paso
3. Ejecuta en modo prueba primero
4. Revisa los logs en la consola
