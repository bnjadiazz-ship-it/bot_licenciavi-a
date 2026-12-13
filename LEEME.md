# Bot de horas - Licencia de conducir Viña del Mar

Todos los días, desde las 11:35, revisa la página durante unos 75 minutos (una vez cada 45 segundos).
Si aparecen horas, te manda un mensaje por Telegram con un botón para entrar a la página de reserva.

## 1. Crear el bot de Telegram
1. En Telegram, busca **@BotFather** y escríbele `/newbot`.
2. Ponle un nombre (ej. "Horas Licencia Benja") y un usuario que termine en `bot`.
3. BotFather te entrega un **token** (algo como `123456:ABC...`). Guárdalo.
4. Abre tu bot nuevo y mándale cualquier mensaje (ej. "hola").
5. Busca **@userinfobot** en Telegram y escríbele: te responde con tu **Id** (un número). Ese es tu `TELEGRAM_CHAT_ID`.

## 2. Subirlo a GitHub
1. Crea una cuenta en github.com (si no tienes).
2. Crea un repositorio nuevo **público** (los públicos tienen minutos ilimitados de GitHub Actions; tus datos van como secretos y no se ven).
3. Sube los archivos de este zip respetando las carpetas (`bot_licencia.py` y `.github/workflows/vigilar.yml`).
   Con "Add file > Upload files" puedes arrastrar la carpeta completa descomprimida.

## 3. Guardar los secretos
En el repositorio: **Settings > Secrets and variables > Actions > New repository secret**. Crea estos tres:
- `TELEGRAM_TOKEN`: el token de BotFather
- `TELEGRAM_CHAT_ID`: tu Id de @userinfobot
- `RUT`: tu RUT sin puntos y con guion

## 4. Probar
Pestaña **Actions > Vigilar horas licencia > Run workflow** (deja el 1). En un minuto
te debería llegar a Telegram "✅ Prueba OK ... hoy no hay cupos".

Desde ahí corre solo todos los días. Cuando haya horas te llega 🚨 con el botón "Tomar hora ahora".

## Notas
- En abril, cuando Chile pasa a horario de invierno, cambia `35 14` por `35 15` en `vigilar.yml`.
- GitHub pausa las tareas programadas si el repositorio pasa 60 días sin cambios; te avisa por correo y se reactiva con un clic.
- Si el bot no logra llegar a la página, te manda un mensaje ⚠️ con el error.
