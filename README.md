# 🤖 Asistente de Soporte IA + CRM

Chatbot de soporte técnico nivel 1 con integración a la API de OpenAI y módulo CRM básico para el registro de clientes e interacciones. Desarrollado en Python con base de datos SQLite.

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-412991?logo=openai)
![SQLite](https://img.shields.io/badge/Base%20de%20datos-SQLite-lightgrey?logo=sqlite)
![Estado](https://img.shields.io/badge/estado-funcional-brightgreen)

---

## 📋 Descripción

Sistema que combina un chatbot de soporte técnico impulsado por IA con un CRM básico para registrar y hacer seguimiento de las interacciones con usuarios. Incluye una base de conocimiento técnico local que se usa como contexto para las respuestas de la IA.

Funciona en dos modos:
- **Con API key de OpenAI**: respuestas inteligentes y contextuales usando GPT-4o-mini
- **Sin API key**: respuestas locales desde la base de conocimiento (ideal para demos offline)

## ✨ Funcionalidades

### 🤖 Chatbot IA
- Consultas en lenguaje natural sobre problemas técnicos
- Respuestas estructuradas paso a paso
- Contexto de base de conocimiento técnico local
- Fallback automático sin conexión a internet

### 📋 CRM Básico
- Registro de clientes y usuarios
- Historial completo de interacciones
- Marcado de tickets como resueltos/pendientes
- Estadísticas por cliente

### 📚 Base de Conocimiento
Incluye soluciones precargadas para:
- Problemas de red y conectividad
- Equipos que no encienden
- Sistemas operativos lentos
- Recuperación de contraseñas
- Impresoras sin funcionamiento
- Conflictos de IP

## 🛠️ Tecnologías

| Tecnología | Uso |
|---|---|
| Python 3.8+ | Lógica principal |
| OpenAI API (gpt-4o-mini) | Generación de respuestas IA |
| SQLite3 | CRM y base de conocimiento |
| `os`, `datetime` | Utilidades del sistema |

## 🗄️ Modelo de base de datos

```
clientes
├── id, nombre, empresa, email, telefono, fecha_reg

interacciones
├── id, cliente_id (FK), canal, tipo
├── consulta, respuesta, resuelto, fecha

base_conocimiento
├── id, categoria, problema, solucion
```

## 🚀 Instalación

```bash
# Clonar el repositorio
git clone https://github.com/sebastiansalas/asistente-soporte-ia.git
cd asistente-soporte-ia

# Instalar dependencias
pip install openai

# (Opcional) Configurar API key de OpenAI
export OPENAI_API_KEY="tu-api-key-aqui"
# En Windows:
# set OPENAI_API_KEY=tu-api-key-aqui

# Ejecutar
python asistente_soporte.py
```

> Sin configurar la API key, la aplicación funciona con respuestas locales.

## 📁 Estructura del proyecto

```
asistente-soporte-ia/
├── asistente_soporte.py   # Aplicación principal
├── crm_soporte.db         # Base de datos (generada automáticamente)
├── requirements.txt       # Dependencias
└── README.md
```

## 📸 Ejemplo de uso

```
  Tú: No tengo internet, ¿qué hago?

  Asistente:
  📶 Pasos para problemas de red:
  1. Verifica el cable de red (o que el Wi-Fi esté activado)
  2. Reinicia el router desconectándolo 30 segundos
  3. Ejecuta: ipconfig /release && ipconfig /renew
  4. Prueba: ping 8.8.8.8
  5. Si persiste, escala el caso a soporte N2

  ¿Se resolvió el problema? (s/n):
```

## 👤 Autor

**Sebastián David Salas Macia**
Estudiante de Ingeniería de Sistemas — Fundación Universitaria de Compensar
📧 saladsebastian3@gmail.com
