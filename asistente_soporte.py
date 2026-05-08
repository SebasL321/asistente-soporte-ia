"""
asistente_soporte.py
Asistente de Soporte con IA + CRM Básico
Autor: Sebastián David Salas Macia — Fundación Universitaria de Compensar

Requiere: pip install openai
Configura tu API key en el archivo .env o como variable de entorno: OPENAI_API_KEY
"""

import sqlite3
import os
import json
from datetime import datetime

# ── INTENTO DE IMPORTAR OPENAI ───────────────────────────────────────────────
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

DB_FILE = "crm_soporte.db"

# ── COLORES ──────────────────────────────────────────────────────────────────
class C:
    R="\033[0m"; B="\033[1m"; CYAN="\033[96m"; GREEN="\033[92m"
    YELLOW="\033[93m"; RED="\033[91m"; GRAY="\033[90m"; MAG="\033[95m"

def clr(t, c): return f"{c}{t}{C.R}"

# ── BASE DE DATOS ────────────────────────────────────────────────────────────
def get_conn():
    return sqlite3.connect(DB_FILE)

def init_db():
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS clientes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre      TEXT NOT NULL,
            empresa     TEXT,
            email       TEXT UNIQUE,
            telefono    TEXT,
            fecha_reg   TEXT
        );

        CREATE TABLE IF NOT EXISTS interacciones (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id  INTEGER NOT NULL,
            canal       TEXT,
            tipo        TEXT,
            consulta    TEXT,
            respuesta   TEXT,
            resuelto    INTEGER DEFAULT 0,
            fecha       TEXT,
            FOREIGN KEY (cliente_id) REFERENCES clientes(id)
        );

        CREATE TABLE IF NOT EXISTS base_conocimiento (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            categoria TEXT,
            problema  TEXT,
            solucion  TEXT
        );
    """)

    conn.execute("SELECT COUNT(*) FROM clientes")
    if conn.execute("SELECT COUNT(*) FROM clientes").fetchone()[0] == 0:
        clientes = [
            ("Laura Gómez",   "Empresa ABC",  "lgomez@abc.com",    "3001112233", "2024-01-10"),
            ("Carlos Méndez", "Empresa ABC",  "cmendez@abc.com",   "3004445566", "2024-01-10"),
            ("Andrea Ruiz",   "Constructora XYZ","aruiz@xyz.com",  "3007778899", "2024-02-15"),
        ]
        conn.executemany(
            "INSERT INTO clientes(nombre,empresa,email,telefono,fecha_reg) VALUES(?,?,?,?,?)",
            clientes
        )

        bk = [
            ("Red","Sin conexión a internet","1. Verificar cable de red. 2. Reiniciar router. 3. ipconfig /renew en cmd. 4. Verificar IP con ipconfig. 5. Hacer ping a 8.8.8.8."),
            ("Hardware","PC no enciende","1. Verificar cable de poder. 2. Probar con otro toma corriente. 3. Revisar botón de encendido. 4. Verificar luz de la fuente de poder."),
            ("Software","Windows lento","1. Ctrl+Shift+Esc → revisar procesos. 2. Deshabilitar programas de inicio. 3. Liberar espacio en disco (mínimo 10% libre). 4. Ejecutar SFC /scannow."),
            ("Credenciales","Contraseña olvidada","1. Solicitar reset al administrador. 2. En Windows: net user <usuario> <nueva_clave>. 3. Registrar el cambio en el sistema."),
            ("Impresoras","Impresora no imprime","1. Verificar que esté encendida y en línea. 2. Cancelar cola de impresión (services.msc → Spooler). 3. Reinstalar controladores desde el sitio del fabricante."),
            ("Red","IP duplicada","1. ipconfig en ambos equipos para identificar conflicto. 2. Asignar IP estática diferente o configurar DHCP. 3. Liberar y renovar IP: ipconfig /release && ipconfig /renew."),
        ]
        conn.executemany(
            "INSERT INTO base_conocimiento(categoria,problema,solucion) VALUES(?,?,?)",
            bk
        )

    conn.commit(); conn.close()

# ── IA: CONSULTA OPENAI ──────────────────────────────────────────────────────
def consultar_ia(pregunta: str, contexto_bk: str) -> str:
    """Llama a la API de OpenAI para responder una consulta de soporte."""
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not OPENAI_AVAILABLE or not api_key:
        return respuesta_mock(pregunta)

    try:
        client = OpenAI(api_key=api_key)
        system_prompt = f"""Eres un asistente de soporte técnico nivel 1 de una empresa colombiana.
Responde en español, de forma clara, paso a paso y sin tecnicismos innecesarios.
Limita tu respuesta a máximo 5 pasos concretos.
Base de conocimiento disponible:
{contexto_bk}
Si la solución está en la base de conocimiento, úsala como guía principal."""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": pregunta}
            ],
            max_tokens=400,
            temperature=0.3
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"[Error API: {e}]\n\n" + respuesta_mock(pregunta)

def respuesta_mock(pregunta: str) -> str:
    """Respuestas de fallback cuando no hay API key disponible."""
    p = pregunta.lower()
    if any(w in p for w in ["internet","red","conexión","conectar"]):
        return ("📶 Pasos para problemas de red:\n"
                "1. Verifica el cable de red (o Wi-Fi activado)\n"
                "2. Reinicia el router desconectándolo 30 segundos\n"
                "3. Ejecuta: ipconfig /release && ipconfig /renew\n"
                "4. Prueba: ping 8.8.8.8\n"
                "5. Si persiste, contacta soporte N2.")
    elif any(w in p for w in ["no enciende","apagado","energía","corriente"]):
        return ("🔌 Equipo sin encender:\n"
                "1. Verifica el cable de poder en el toma y en el equipo\n"
                "2. Prueba con un toma diferente\n"
                "3. Observa si el LED de la fuente de poder enciende\n"
                "4. Si hay UPS, verifica su estado\n"
                "5. Escala a mantenimiento de hardware si no enciende.")
    elif any(w in p for w in ["lento","tarda","demora","lenta"]):
        return ("⚡ Equipo lento:\n"
                "1. Abre el Administrador de tareas (Ctrl+Shift+Esc)\n"
                "2. Revisa el uso de CPU, RAM y Disco\n"
                "3. Deshabilita programas de inicio innecesarios\n"
                "4. Libera espacio en disco (se necesita mínimo 10% libre)\n"
                "5. Ejecuta: sfc /scannow en CMD como administrador.")
    elif any(w in p for w in ["contraseña","password","acceso","sesión"]):
        return ("🔑 Problemas de acceso:\n"
                "1. Verifica que el Bloq Mayús esté desactivado\n"
                "2. Solicita reset de contraseña al administrador de sistemas\n"
                "3. En dominio Windows: net user <usuario> <nueva_clave> /domain\n"
                "4. Registra el cambio en el sistema de tickets\n"
                "5. Informa al usuario la nueva clave de forma segura.")
    else:
        return ("🤖 Asistente de soporte (modo sin conexión):\n"
                "No encontré una solución específica en la base de conocimiento.\n"
                "Pasos generales recomendados:\n"
                "1. Documenta el problema con capturas de pantalla\n"
                "2. Reinicia el equipo y verifica si el problema persiste\n"
                "3. Revisa el log de eventos en Windows (eventvwr)\n"
                "4. Escala el ticket a soporte N2 con toda la información recopilada.")

# ── BUSCAR EN BASE DE CONOCIMIENTO ──────────────────────────────────────────
def buscar_bk(pregunta: str) -> str:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT categoria, problema, solucion FROM base_conocimiento")
    bk = c.fetchall()
    conn.close()
    p = pregunta.lower()
    matches = []
    for cat, prob, sol in bk:
        if any(w in p for w in prob.lower().split()[:3]):
            matches.append(f"[{cat}] {prob}: {sol}")
    return "\n".join(matches[:2]) if matches else ""

# ── MÓDULO: CHATBOT ──────────────────────────────────────────────────────────
def chatbot():
    print(clr("\n  ╔══════════════════════════════════════════════╗", C.CYAN))
    print(clr("  ║  🤖 ASISTENTE DE SOPORTE IA                  ║", C.CYAN))
    print(clr("  ╚══════════════════════════════════════════════╝", C.CYAN))

    if not OPENAI_AVAILABLE:
        print(clr("  ⚠ OpenAI no instalado. Usando respuestas locales.", C.YELLOW))
    elif not os.environ.get("OPENAI_API_KEY"):
        print(clr("  ⚠ Sin OPENAI_API_KEY. Usando respuestas locales.", C.YELLOW))
    else:
        print(clr("  ✅ Conectado a OpenAI GPT-4o-mini", C.GREEN))

    print(clr("\n  Escribe tu consulta técnica o 'salir' para volver.\n", C.GRAY))

    # Seleccionar cliente
    nombre_cliente = input(clr("  Tu nombre (Enter para anónimo): ", C.YELLOW)).strip() or "Anónimo"

    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id FROM clientes WHERE nombre LIKE ?", (f"%{nombre_cliente}%",))
    cl = c.fetchone()
    cliente_id = cl[0] if cl else None

    if not cliente_id:
        conn.execute(
            "INSERT OR IGNORE INTO clientes(nombre,empresa,email,telefono,fecha_reg) VALUES(?,?,?,?,?)",
            (nombre_cliente, "", "", "", datetime.now().strftime("%Y-%m-%d"))
        )
        conn.commit()
        c.execute("SELECT id FROM clientes WHERE nombre=?", (nombre_cliente,))
        cliente_id = c.fetchone()[0]
    conn.close()

    while True:
        print()
        consulta = input(clr("  Tú: ", C.CYAN)).strip()
        if not consulta or consulta.lower() in ("salir","exit","q"):
            break

        print(clr("\n  🤖 Buscando solución...", C.GRAY))
        contexto = buscar_bk(consulta)
        respuesta = consultar_ia(consulta, contexto)

        print(f"\n  {clr('Asistente:', C.GREEN + C.B)}")
        for linea in respuesta.split("\n"):
            print(f"  {linea}")

        # Guardar en CRM
        conn = get_conn()
        conn.execute(
            "INSERT INTO interacciones(cliente_id,canal,tipo,consulta,respuesta,resuelto,fecha) VALUES(?,?,?,?,?,?,?)",
            (cliente_id, "Chat", "Consulta IA", consulta, respuesta, 0, datetime.now().strftime("%Y-%m-%d %H:%M"))
        )
        conn.commit(); conn.close()

        resuelto = input(clr("\n  ¿Se resolvió el problema? (s/n): ", C.YELLOW)).strip().lower()
        if resuelto == "s":
            conn = get_conn()
            conn.execute("UPDATE interacciones SET resuelto=1 WHERE cliente_id=? ORDER BY id DESC LIMIT 1", (cliente_id,))
            conn.commit(); conn.close()
            print(clr("  ✅ Interacción marcada como resuelta.", C.GREEN))

# ── MÓDULO: CRM ──────────────────────────────────────────────────────────────
def ver_crm():
    conn = get_conn()
    c = conn.cursor()
    print(clr("\n  ── CLIENTES REGISTRADOS ──", C.BOLD + C.CYAN))
    c.execute("SELECT id, nombre, empresa, email, fecha_reg FROM clientes ORDER BY fecha_reg DESC")
    for cl in c.fetchall():
        c2 = conn.cursor()
        c2.execute("SELECT COUNT(*), SUM(resuelto) FROM interacciones WHERE cliente_id=?", (cl[0],))
        stats = c2.fetchone()
        total = stats[0] or 0
        resuelt = int(stats[1] or 0)
        print(f"\n  {clr(cl[1], C.B + C.WHITE)} — {clr(cl[2] or 'N/A', C.GRAY)}")
        print(f"  {clr('Email:', C.GRAY)} {cl[3] or '—'}  |  {clr('Interacciones:', C.GRAY)} {total}  |  {clr('Resueltas:', C.GRAY)} {clr(str(resuelt), C.GREEN)}")

    print(clr("\n  ── ÚLTIMAS INTERACCIONES ──", C.BOLD + C.CYAN))
    c.execute("""
        SELECT cl.nombre, i.consulta, i.respuesta, i.resuelto, i.fecha
        FROM interacciones i JOIN clientes cl ON cl.id = i.cliente_id
        ORDER BY i.fecha DESC LIMIT 10
    """)
    for it in c.fetchall():
        icon = "✅" if it[3] else "⏳"
        print(f"\n  {icon} {clr(it[4], C.YELLOW)}  {clr(it[0], C.CYAN)}")
        print(f"  {clr('Consulta:', C.GRAY)} {it[1][:80]}...")
    conn.close()

# ── MENÚ ─────────────────────────────────────────────────────────────────────
def menu():
    init_db()
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(clr("""
  ╔══════════════════════════════════════════════════════╗
  ║   🤖 ASISTENTE DE SOPORTE IA + CRM  v1.0            ║
  ║   Sebastián Salas — Fundación Universitaria          ║
  ╠══════════════════════════════════════════════════════╣
  ║  1. Chatbot de soporte técnico (IA)                  ║
  ║  2. Ver CRM (clientes e interacciones)               ║
  ║  3. Ver base de conocimiento                         ║
  ║  0. Salir                                            ║
  ╚══════════════════════════════════════════════════════╝
        """, C.MAG))

        op = input(clr("  Opción: ", C.YELLOW)).strip()
        if op == "1": chatbot()
        elif op == "2": ver_crm(); input(clr("\n  [Enter]", C.GRAY))
        elif op == "3":
            conn = get_conn()
            rows = conn.execute("SELECT categoria, problema FROM base_conocimiento").fetchall()
            conn.close()
            print(clr("\n  BASE DE CONOCIMIENTO\n", C.B + C.CYAN))
            for r in rows:
                print(f"  {clr(r[0].ljust(16), C.YELLOW)} {r[1]}")
            input(clr("\n  [Enter]", C.GRAY))
        elif op == "0":
            print(clr("\n  Hasta luego. ✓\n", C.GRAY)); break

if __name__ == "__main__":
    menu()
