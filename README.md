# 📸 InstaScraper Pro

**Proyecto Académico:** Dispositivos Móviles (10mo Semestre)  
**Desarrollador:** Alejandro  
**Institución:** Ingeniería en Sistemas de Información, Universidad Central del Ecuador  

---

## 📖 Descripción del Proyecto

InstaScraper Pro es una herramienta automatizada de **Web Scraping** desarrollada en Python, diseñada para extraer información pública y recursos multimedia (imágenes) de perfiles de Instagram. 

El proyecto demuestra la implementación de un flujo completo de extracción de datos, superando los desafíos típicos de las aplicaciones modernas (como Single Page Applications) y las protecciones anti-bot básicas. Cuenta con una arquitectura desacoplada que separa la lógica de extracción de la interfaz gráfica de usuario.

## 🛠️ Stack Tecnológico

* **Lenguaje Base:** Python 3.9+
* **Interfaz de Usuario (Frontend):** [Streamlit](https://streamlit.io/) - Utilizado en `app.py` para levantar una aplicación web interactiva que permite a los usuarios ingresar los parámetros de búsqueda de forma amigable.
* **Motor de Automatización (Backend):** [Playwright](https://playwright.dev/) - Implementado en `scraper_logic.py` y `main.py` para instrumentar un navegador Chromium real. Permite la navegación dinámica, ejecución de JavaScript y renderizado completo del DOM.
* **Procesamiento de Datos:** Módulo `re` (Expresiones Regulares) nativo de Python para la extracción precisa de métricas.

## 🧠 Arquitectura y Lógica del Proceso de Scraping

Para cumplir con el objetivo de extraer datos de una plataforma altamente protegida como Instagram, se implementaron las siguientes estrategias técnicas:

### 1. Manejo de Estado y Evasión del "Auth Wall"
Instagram bloquea rápidamente las peticiones anónimas puras redirigiendo al usuario a la página de inicio de sesión (`/login`). Para mitigar esto, el scraper utiliza un **contexto persistente** (`user_data_dir="./browser_session"`). Al iniciar sesión manualmente por primera vez, las *cookies* y *tokens* se guardan localmente. En ejecuciones posteriores, Playwright inyecta esta sesión, permitiendo que el bot navegue como un usuario autenticado y evadiendo el error HTTP 429 (Rate Limiting).

### 2. Navegación Resiliente y Anti-Modales
La interfaz web de Instagram suele inyectar ventanas emergentes (*pop-ups*) o modales que interrumpen la automatización (ej. "Activar notificaciones"). La lógica incluye:
* Espera explícita a que el estado de red se estabilice (`wait_for_load_state("domcontentloaded")`).
* **Clics de seguridad (Blind Clicks):** Se programa un clic en coordenadas neutrales de la pantalla (`page.mouse.click(10, 10)`) para forzar el cierre de cualquier modal superpuesto antes de interactuar con el DOM principal.
* **Scroll Programado:** Se simula el comportamiento humano deslizando la página (`page.mouse.wheel`) para asegurar que las imágenes implementadas con *Lazy Loading* se carguen en el código fuente.

### 3. Extracción de Metadatos mediante Expresiones Regulares (Regex)
La información principal del perfil (cantidad de seguidores, seguidos y publicaciones) se captura leyendo la etiqueta oculta `<meta name="description">`. Como el formato de esta cadena puede variar, se implementó un algoritmo basado en **Regex** (`r'([\d\.,KMBkmb]+)\s*(?:Followers|seguidores)'`) para aislar y extraer únicamente los valores numéricos intactos, independientemente del idioma de la cuenta.

### 4. Extracción de Recursos y Fallbacks
El bot busca todos los elementos bajo el selector `"main img"`. Se aplica un filtrado para descartar imágenes pequeñas (como íconos o miniaturas de 150x150) y conservar únicamente las publicaciones reales. Posteriormente, las imágenes válidas se descargan utilizando la librería `requests` y se almacenan en una carpeta dinámica nombrada según el usuario objetivo.

## 📂 Estructura del Repositorio

```text
📦 InstaScrap
 ┣ 📜 app.py               # Aplicación web interactiva (Frontend con Streamlit)
 ┣ 📜 scraper_logic.py     # Lógica central de scraping encapsulada como función
 ┣ 📜 main.py              # Versión original del scraper ejecutable por consola (CLI)
 ┣ 📜 requirements.txt     # Manifiesto de dependencias de Python
 ┗ 📜 .gitignore           # Archivo de exclusión de seguridad (protege la sesión)