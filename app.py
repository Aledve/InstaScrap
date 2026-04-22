import streamlit as st
from scraper_logic import ejecutar_scraper
import asyncio
import sys
import re

# --- PARCHE PARA CONVIVENCIA ENTRE STREAMLIT + PLAYWRIGHT EN WINDOWS ---
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
# ----------------------------------------------------

# Configuración de la página
st.set_page_config(page_title="Insta Scraper Pro", page_icon="📸", layout="centered")

st.title("📸 InstaScraper")
st.markdown("Extrae información e imágenes de perfiles públicos de Instagram automáticamente.")

st.divider()

# Formularios de Entrada
col1, col2 = st.columns(2)

with col1:
    usuario_input = st.text_input("👤 Nombre de Usuario", placeholder="ej. soyevapartis")

with col2:
    limite_input = st.number_input("🔢 Imágenes a descargar", min_value=1, max_value=20, value=5)


# Botón de Acción
if st.button("🚀 Iniciar Scraping", type="primary", use_container_width=True):
    usuario_limpio = usuario_input.strip()
    
    if not usuario_limpio:
        st.warning("Por favor, ingresa un nombre de usuario válido.")
    else:
        with st.spinner(f'Conectando con el perfil de @{usuario_limpio}... esto puede tomar unos segundos.'):
            
            # Llamamos a tu código backend
            datos = ejecutar_scraper(usuario_limpio, int(limite_input))
            
            if datos["status"] == "success":
                
                # 1. Título dinámico del perfil
                st.subheader(f"👤 Perfil de @{usuario_limpio}")
                
                # --- 2. ALGORITMO REGEX DE ALTA PRECISIÓN ---
                stats_string = datos["stats"] 
                
                # Buscamos patrones exactos ignorando mayúsculas/minúsculas
                followers_match = re.search(r'([\d\.,KMBkmb]+)\s*(?:Followers|seguidores)', stats_string, re.IGNORECASE)
                following_match = re.search(r'([\d\.,KMBkmb]+)\s*(?:Following|seguidos)', stats_string, re.IGNORECASE)
                posts_match = re.search(r'([\d\.,KMBkmb]+)\s*(?:Posts|publicaciones)', stats_string, re.IGNORECASE)
                
                # Asignamos el resultado o "N/A" si no lo encuentra
                followers = followers_match.group(1) if followers_match else "N/A"
                following = following_match.group(1) if following_match else "N/A"
                posts = posts_match.group(1) if posts_match else "N/A"
                # --------------------------------------------
                
                # 3. Recuadros independientes para estadísticas del perfil
                col_f1, col_f2, col_f3 = st.columns(3)
                col_f1.metric(label="👥 Seguidores", value=followers)
                col_f2.metric(label="👤 Seguidos", value=following)
                col_f3.metric(label="📝 Publicaciones", value=posts)
                
                st.divider()
                
                # 4. Datos de la descarga
                st.subheader("📥 Detalles de la Descarga")
                col_a, col_b = st.columns(2)
                col_a.metric(label="🖼️ Archivos Descargados", value=datos["descargadas"])
                col_b.metric(label="📂 Carpeta de Destino", value=datos["mensaje"].split(":")[-1].strip())
                
                st.divider()
                
                # 5. Mensaje de éxito movido al final
                st.success("✅ ¡Scraping finalizado con éxito!")
                
            else:
                st.error("Error en la extracción.")
                st.write(datos["mensaje"])