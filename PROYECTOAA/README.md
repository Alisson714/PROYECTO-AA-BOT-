# 🤖 Bot de WhatsApp para Restaurante CH Farina

## 🚀 Características Principales

### ✅ Funcionalidades Implementadas
- **Chatbot inteligente** para tomar pedidos vía WhatsApp
- **Menú completo** con pizzas, pastas, ensaladas, postres y bebidas
- **Sistema de zonas** de entrega (Norte, Sur, Valle, Cumbayá, Tumbaco)
- **Validaciones de negocio** (horarios, stock, montos mínimos)
- **Persistencia de datos** con SQLite (no se pierden estados)
- **Control de inventario** en tiempo real
- **Múltiples métodos de pago** (efectivo, transferencia, tarjeta)

### 🔧 Mejoras Técnicas Implementadas

#### 1. **Persistencia de Datos**
- Base de datos SQLite para guardar estados de usuarios
- Tablas para: estados de usuarios, pedidos, inventario
- Los pedidos no se pierden al reiniciar el servidor

#### 2. **Validaciones de Negocio**
- **Horarios de atención**: 9:00 AM - 11:00 PM
- **Control de stock**: Verifica disponibilidad antes de agregar
- **Límites de pedidos**: Máximo 10 productos, monto mínimo $5
- **Validación de tamaños**: Según categoría del producto

#### 3. **Sistema de Inventario**
- Stock inicial configurado automáticamente
- Actualización en tiempo real al confirmar pedidos
- Verificación antes de agregar productos

## 📁 Estructura del Proyecto

```
PROYECTOAA/
├── codigooooo.py          # Archivo principal del bot
├── database.py            # Gestión de base de datos SQLite
├── business_logic.py      # Validaciones de negocio
├── requirements.txt       # Dependencias del proyecto
├── restaurant_bot.db      # Base de datos SQLite (se crea automáticamente)
└── README.md             # Este archivo
```

## 🛠️ Instalación y Configuración

### 1. Instalar Dependencias
```bash
pip install -r requirements.txt
```

### 2. Ejecutar el Bot
```bash
python codigooooo.py
```

### 3. Configurar Webhook de Twilio
- URL: `http://tu-servidor.com/webhook`
- Método: POST

## 🗄️ Base de Datos

### Tablas Creadas Automáticamente:

#### `user_states`
- Almacena estados de conversación de cada usuario
- Campos: phone_number, zona, pedido, esperando_tamano

#### `pedidos`
- Registra todos los pedidos completados
- Campos: id, phone_number, pedido_data, total, metodo_pago, estado

#### `inventario`
- Control de stock de productos
- Campos: categoria, producto, stock, precio

## 🎯 Flujo de Conversación

1. **Saludo** → Usuario envía mensaje
2. **Zona** → Selecciona zona de entrega
3. **Menú** → Usuario escribe "menu"
4. **Categoría** → Selecciona número (1-5)
5. **Producto** → Escribe nombre del producto
6. **Tamaño** → Selecciona tamaño si es necesario
7. **Confirmación** → Escribe "confirmar"
8. **Pago** → Selecciona método de pago
9. **Entrega** → Envía ubicación

## 🔍 Validaciones Implementadas

### Horarios
- Solo acepta pedidos de 9:00 AM a 11:00 PM
- Mensaje automático fuera de horario

### Stock
- Verifica disponibilidad antes de agregar
- Actualiza inventario al confirmar pedido

### Pedidos
- Máximo 10 productos por pedido
- Monto mínimo $5
- Validación de tamaños por categoría

### Zonas
- Solo acepta pedidos de zona "norte"
- Redirige a otras sucursales

## 📊 Monitoreo

### Logs
- Todos los mensajes se registran
- Errores se capturan y reportan
- Estados de usuarios se guardan

### Base de Datos
- Consultas SQL para ver pedidos pendientes
- Historial completo de pedidos
- Control de inventario en tiempo real

## 🚨 Solución de Problemas

### Error: "No module named 'flask'"
```bash
pip install flask twilio
```

### Error: "No module named 'twilio'"
```bash
pip install twilio
```

### Base de datos corrupta
```bash
rm restaurant_bot.db
python codigooooo.py  # Se recrea automáticamente
```

## 📈 Próximas Mejoras

- [ ] Panel de administración web
- [ ] Notificaciones por email
- [ ] Integración con sistema de pagos
- [ ] Reportes de ventas
- [ ] Sistema de promociones
- [ ] Chat con soporte humano

## 🤝 Contribución

Para contribuir al proyecto:
1. Fork el repositorio
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver archivo LICENSE para más detalles.
