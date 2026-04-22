from playwright.sync_api import sync_playwright
import requests
import os
import time
from dotenv import load_dotenv

# 1. Cargar variables
load_dotenv()
TARGET_USER = os.getenv("TARGET_USER")

def scraper_playwright():
    print(f"🚀 Iniciando automatización moderna para: @{TARGET_USER}...")
    
    with sync_playwright() as p:
        session_dir = "./browser_session"
        
        print("🌐 Levantando navegador Chromium...")
        browser = p.chromium.launch_persistent_context(
            user_data_dir=session_dir,
            headless=False, 
            slow_mo=100,
            viewport={'width': 1280, 'height': 800}
        )
        
        page = browser.pages[0]
        print("🔗 Entrando a Instagram...")
        page.goto("https://www.instagram.com/")
        
        if page.url == "https://www.instagram.com/":
            print("\n🔒 ATENCIÓN: Si no has iniciado sesión, hazlo ahora en la ventana que se abrió.")
            print("💡 TIP: Cierra cualquier cartel de 'Activar Notificaciones' que te salga.")
            print("⏳ El script pausará 40 segundos para darte tiempo...")
            page.wait_for_timeout(40000)
            
        print(f"\n🔍 Buscando el perfil de @{TARGET_USER}...")
        page.goto(f"https://www.instagram.com/{TARGET_USER}/")
        
        try:
            # Estabilizamos la carga de la página
            page.wait_for_load_state("domcontentloaded")
            
            # Truco Ninja: Hacemos un clic en la esquina superior izquierda
            # Esto ayuda a cerrar clics fuera de modales molestos o menús desplegables
            page.mouse.click(10, 10)
            page.wait_for_timeout(1000)

            print("⏳ Esperando a que carguen las publicaciones...")
            # Selector más amplio: Busca imágenes dentro del contenedor principal
            page.wait_for_selector("main img", timeout=15000)
            
            page.mouse.wheel(0, 800)
            page.wait_for_timeout(2000)
            
            # Extraemos las imágenes usando el nuevo selector
            imagenes = page.query_selector_all("main img")
            
            target_folder = f"{TARGET_USER}_playwright"
            os.makedirs(target_folder, exist_ok=True)
            
            urls_validas = []
            for img in imagenes:
                url = img.get_attribute("src")
                if url and "http" in url and "150x150" not in url:
                    urls_validas.append(url)
                    if len(urls_validas) == 10:
                        break
                        
            print(f"📸 Se encontraron imágenes. Descargando {len(urls_validas)} publicaciones...")
            
            for i, img_url in enumerate(urls_validas):
                print(f"   [{i+1}/{len(urls_validas)}] Descargando archivo...")
                img_data = requests.get(img_url).content
                with open(f"{target_folder}/post_{i+1}.jpg", 'wb') as f:
                    f.write(img_data)
                time.sleep(1)
                
            print(f"\n✨ ¡Scraping completado con éxito! Proyecto listo en: {target_folder}")
            
        except Exception as e:
            # 🔥 HERRAMIENTA DE DEBUG PRO 🔥
            ruta_foto = "escena_del_crimen.png"
            page.screenshot(path=ruta_foto)
            print(f"\n❌ Ocurrió un error leyendo la página.")
            print(f"📸 Se ha guardado una captura llamada '{ruta_foto}' en tu proyecto.")
            print("👉 Abre la imagen en VS Code para ver EXACTAMENTE qué modal estaba bloqueando la pantalla.")
            
        finally:
            print("Cerrando entorno...")
            browser.close()

if __name__ == "__main__":
    scraper_playwright()