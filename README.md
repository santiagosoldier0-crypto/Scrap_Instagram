# 📊 Instagram Scraper + Big Five Personality Analyzer

Este proyecto permite:

1. **Scrapear datos de un perfil de Instagram**
2. **Guardar la sesión automáticamente (sin login repetido)**
3. **Analizar la personalidad del usuario usando el modelo Big Five**
4. **Utilizar inteligencia artificial (Gemini) para interpretar el comportamiento digital**

---

# 🧠 Arquitectura del Proyecto

El sistema está dividido en dos módulos principales:

```
project/
├── scraper/
│   ├── main_scraper.py
│   ├── instagram_scraper.py
│   └── instagram_session.py
│
├── analyzer/
│   ├── main_analyzer.py
│   └── analyzer_personality.py
│
├── data/
│   ├── instagram_state.json      (IGNORADO)
│   ├── dilanesalvaje.json        (output scraping)
│   └── personality.json          (output análisis)
│
├── .env                          (IGNORADO)
├── example.env                   (plantilla)
├── example_instagram_state.json  (plantilla)
└── .gitignore
```

---

# 🔄 Flujo del Sistema

## 1. Scraping

```
main_scraper.py
   ↓
CookiesManager → verifica sesión
   ↓
InstagramScraper → extrae datos
   ↓
data/usuario.json
```

---

## 2. Análisis

```
main_analyzer.py
   ↓
GeminiPersonalityAnalyzer
   ↓
data/personality.json
```

---

# 🕷️ MÓDULO SCRAPER

## 📌 main_scraper.py

Es el **punto de entrada del scraping**.

### Función:

* Verifica si existe una sesión
* Si no existe → inicia login manual
* Ejecuta el scraper

---

## 🍪 CookiesManager (instagram_session.py)

### Responsabilidad:

Gestionar la sesión de Instagram usando `storage_state`

### Qué hace:

* Verifica si existe `instagram_state.json`
* Si no existe:

  * Abre el navegador
  * Permite login manual
  * Guarda la sesión

### Importante:

* Evita loguearte cada vez
* Guarda cookies + localStorage + sessionStorage

---

## 🧠 InstagramScraper (instagram_scraper.py)

### Responsabilidad:

Extraer datos del perfil de Instagram

---

### 🔹 get_user_info()

Obtiene información del perfil usando API interna:

* username
* biografía
* seguidores
* seguidos
* número de posts

---

### 🔹 handle_response()

**Parte más importante del scraper**

* Intercepta respuestas del navegador
* Filtra requests GraphQL
* Extrae:

  * id
  * caption
  * likes

👉 No scrapea HTML → usa datos internos

---

### 🔹 get_comments()

Obtiene comentarios usando GraphQL:

* Usa `query_hash`
* Devuelve lista de comentarios

---

### 🔹 run()

Orquesta todo el scraping:

1. Abre navegador
2. Carga sesión
3. Navega al perfil
4. Hace scroll (dispara requests)
5. Captura posts automáticamente
6. Obtiene comentarios
7. Guarda resultado en JSON

---

# 🤖 MÓDULO ANALYZER

## 📌 main_analyzer.py

Punto de entrada del análisis.

### Función:

* Lee JSON generado por scraper
* Ejecuta análisis con IA
* Guarda resultado

---

## 🧠 GeminiPersonalityAnalyzer (analyzer_personality.py)

### Responsabilidad:

Analizar personalidad usando IA

---

### 🔹 build_prompt()

Construye el prompt para la IA con:

* captions
* comentarios

---

### 🔹 analyze_file()

1. Lee archivo JSON
2. Genera prompt
3. Llama a Gemini API
4. Devuelve resultado estructurado

---

# 🧬 MODELO BIG FIVE

El sistema analiza 5 rasgos:

| Rasgo             | Descripción              |
| ----------------- | ------------------------ |
| Openness          | Creatividad y curiosidad |
| Conscientiousness | Disciplina               |
| Extraversion      | Sociabilidad             |
| Agreeableness     | Empatía                  |
| Neuroticism       | Estabilidad emocional    |

---

# ⚙️ CONFIGURACIÓN

## 🔑 .env

No se sube al repositorio.

Usa `example.env` como base:

```
GEMINI_API_KEY=TU_API_KEY
```

---

## 🍪 instagram_state.json

Tampoco se sube.

Usa `example_instagram_state.json` como referencia.

Este archivo:

* Se genera automáticamente
* Contiene la sesión autenticada

---

# ▶️ CÓMO EJECUTAR

## 1. Crear entorno virtual

```bash
python -m venv .venv
```

---

## 2. Activar entorno

```bash
.venv\Scripts\activate   # Windows
source .venv/bin/activate # Linux/Mac
```

---

## 3. Instalar dependencias

```bash
pip install playwright playwright-stealth google-genai python-dotenv
playwright install
```

---

## 4. Configurar variables

Crear `.env` basado en `example.env`

---

## 5. Ejecutar scraping

```bash
python scraper/main_scraper.py
```

👉 Primera vez:

* Se abrirá el navegador
* Debes hacer login manual

👉 Resultado:

```
data/dilanesalvaje.json
```

---

## 6. Ejecutar análisis

```bash
python analyzer/main_analyzer.py
```

👉 Resultado:

```
data/personality.json
```

---

# ⚠️ CONSIDERACIONES IMPORTANTES

* La sesión puede expirar → deberás loguearte nuevamente
* Instagram puede cambiar sus endpoints internos
* El análisis de personalidad es una **estimación**, no un diagnóstico real

---

# 🔒 SEGURIDAD

El proyecto usa `.gitignore` para evitar subir:

* `.env` (API keys)
* `instagram_state.json` (sesión)

---

# 🚀 POSIBLES MEJORAS

* Análisis de múltiples perfiles
* Visualización gráfica (radar chart)
* API REST (integración con backend)
* Uso de proxies y rotación de cuentas
* Filtrado avanzado de comentarios

---

# 🎯 RESUMEN

Este proyecto implementa un pipeline completo:

> **Extracción de datos → Procesamiento → Análisis con IA**

Usando:

* Automatización de navegador (Playwright)
* APIs internas de Instagram (GraphQL)
* Inteligencia artificial (Gemini)
* Modelo psicológico Big Five

---

# 📌 FRASE CLAVE

> “El scraper captura cómo actúa el usuario; la IA interpreta qué significa ese comportamiento.”

---
