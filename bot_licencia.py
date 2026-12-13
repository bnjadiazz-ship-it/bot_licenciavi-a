"""
Bot vigilante de horas - Licencia de conducir Viña del Mar
Revisa la página de reserva cada cierto tiempo y avisa por Telegram
cuando deja de aparecer el mensaje "no hay cupos disponibles".

Variables de entorno (se configuran como "Secrets" en GitHub):
  TELEGRAM_TOKEN   -> token del bot que te da @BotFather
  TELEGRAM_CHAT_ID -> tu id de chat de Telegram
  RUT              -> RUT sin puntos y con guion, ej: 12345678-9
Opcionales:
  TIPO_TRAMITE     -> 001 = Primera vez (por defecto), 002 = Renovación
  MINUTOS          -> cuántos minutos vigilar en cada ejecución (por defecto 75)
  INTERVALO        -> segundos entre revisiones (por defecto 45)
  MODO_PRUEBA      -> "1" para hacer una sola revisión y mandar siempre un mensaje
"""
import html
import os
import re
import sys
import time

import requests

URL = "https://sertex2.stonline.cl/VinaDelMar/CuposAtencion/Formularios/usuario.aspx"
TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
RUT = os.environ["RUT"].strip()
TIPO = os.environ.get("TIPO_TRAMITE", "001")
MINUTOS = float(os.environ.get("MINUTOS", "75"))
INTERVALO = int(os.environ.get("INTERVALO", "45"))
MODO_PRUEBA = os.environ.get("MODO_PRUEBA", "0") == "1"

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                         "(KHTML, like Gecko) Chrome/120 Safari/537.36"}


def telegram(texto, con_boton=False):
    datos = {"chat_id": CHAT_ID, "text": texto, "parse_mode": "HTML",
             "disable_web_page_preview": True}
    if con_boton:
        datos["reply_markup"] = {"inline_keyboard": [[
            {"text": "📅 Tomar hora ahora", "url": URL}]]}
    try:
        requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                      json=datos, timeout=20)
    except Exception as e:  # no detener el bot si Telegram falla una vez
        print("Error enviando a Telegram:", e)


def campos_ocultos(pagina):
    campos = {}
    for m in re.finditer(r'<input[^>]*type="hidden"[^>]*>', pagina, re.I):
        tag = m.group(0)
        n = re.search(r'name="([^"]*)"', tag)
        v = re.search(r'value="([^"]*)"', tag)
        if n:
            campos[n.group(1)] = html.unescape(v.group(1)) if v else ""
    return campos


def texto_visible(pagina):
    """Texto aproximado de la página, para mostrar qué apareció."""
    p = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", pagina)
    p = re.sub(r"(?s)<[^>]+>", " ", p)
    p = html.unescape(p)
    return re.sub(r"\s+", " ", p).strip()


def consultar():
    """Devuelve (estado, detalle). estado: 'sin_cupos', 'hay_algo' o 'error'."""
    s = requests.Session()
    s.headers.update(HEADERS)
    r1 = s.get(URL, timeout=30)
    r1.raise_for_status()
    datos = campos_ocultos(r1.text)
    datos.update({"__EVENTTARGET": "lnkIngresar", "__EVENTARGUMENT": "",
                  "txtRut": RUT, "tipoTramite": TIPO})
    r2 = s.post(URL, data=datos, timeout=30)
    r2.raise_for_status()
    pagina = r2.text

    if re.search(r"no hay cupos", pagina, re.I):
        return "sin_cupos", ""

    # Si la página muestra otro mensaje emergente (por ejemplo RUT inválido), lo capturamos
    msg = re.search(r"MostrarMensaje\('(.*?)',\s*'(.*?)'\)", pagina, re.S)
    if msg:
        detalle = texto_visible(msg.group(1))
        if re.search(r"rut|inv[aá]lid|error", detalle, re.I):
            return "error", detalle
        return "hay_algo", detalle

    # Página distinta (probablemente el calendario): mandamos un extracto
    return "hay_algo", texto_visible(pagina)[:700]


def main():
    fin = time.time() + MINUTOS * 60
    revisiones, errores_seguidos, aviso_error = 0, 0, False

    while True:
        revisiones += 1
        try:
            estado, detalle = consultar()
            errores_seguidos = 0
        except Exception as e:
            estado, detalle = "error", str(e)[:300]
            errores_seguidos += 1

        hora = time.strftime("%H:%M:%S")
        print(f"[{hora}] revisión {revisiones}: {estado}")

        if estado == "hay_algo":
            telegram("🚨 <b>¡Parece que hay horas disponibles!</b>\n"
                     "Licencia de conducir Viña del Mar - Primera vez\n\n"
                     f"Lo que muestra la página:\n<i>{html.escape(detalle)}</i>\n\n"
                     f"Entra rápido, pon tu RUT ({html.escape(RUT)}) y elige la hora 👇",
                     con_boton=True)
            return

        if estado == "error" and (errores_seguidos >= 5 or "rut" in detalle.lower()) and not aviso_error:
            telegram(f"⚠️ El bot no pudo revisar la página:\n<code>{html.escape(detalle)}</code>")
            aviso_error = True

        if MODO_PRUEBA:
            telegram("✅ Prueba OK: el bot llegó a la página y "
                     + ("hoy <b>no hay cupos</b>." if estado == "sin_cupos" else f"el resultado fue: {estado}"))
            return

        if time.time() + INTERVALO > fin:
            break
        time.sleep(INTERVALO)

    print(f"Fin de la ventana: {revisiones} revisiones, sin cupos.")


if __name__ == "__main__":
    sys.exit(main())
