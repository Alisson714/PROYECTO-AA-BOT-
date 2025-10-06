# Configuracion del Bot CH Farina

# Configuracion de la aplicacion
APP_NAME = "CH Farina Bot"
APP_VERSION = "1.0.0"
DEBUG = True

# Configuracion de la base de datos
DATABASE_NAME = "restaurant_bot.db"

# Configuracion de horarios
HORARIO_APERTURA = 9  # 9:00 AM
HORARIO_CIERRE = 23   # 11:00 PM

# Configuracion de pedidos
MAX_PRODUCTOS_POR_PEDIDO = 10
MONTO_MINIMO_PEDIDO = 5.0

# Configuracion de zonas
ZONA_ACTUAL = "norte"
ZONAS_DISPONIBLES = ["norte", "sur", "valle", "cumbaya", "tumbaco"]

# Configuracion de Twilio (opcional)
TWILIO_WEBHOOK_URL = "/webhook"

# Configuracion de logging
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
