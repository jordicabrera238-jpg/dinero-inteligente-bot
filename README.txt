DINERO INTELIGENTE — PAQUETE DE PRUEBA

Incluye bot.py, requirements.txt y una guía PDF.

NO está desplegado ni conectado a tu bot. Mantén el repositorio privado y nunca publiques el token.
Para Render Web Service:
Build command: pip install -r requirements.txt
Start command: uvicorn bot:app --host 0.0.0.0 --port $PORT
Variables privadas requeridas: BOT_TOKEN y WEBHOOK_SECRET.
Render proporciona RENDER_EXTERNAL_HOSTNAME automáticamente.

El bot cobra en Telegram Stars (XTR), como exige Telegram para bienes digitales dentro de Telegram. El precio de ejemplo es 100 Stars; revisarlo antes de activar ventas.
Completa /terms y /ayuda con tus datos reales y condiciones. El ejemplo no incluye base de datos duradera, reembolsos automáticos, ni documentación legal completa. Guarda telegram_payment_charge_id para gestionar posibles reembolsos.
Prueba primero en un bot de pruebas. Render gratuito puede suspender servicios inactivos y no garantiza disponibilidad continua. No hay garantía de ingresos.
