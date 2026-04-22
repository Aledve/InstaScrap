from playwright.sync_api import sync_playwright
import requests
import os
import time

def ejecutar_scraper(usuario, cantidad_limite):
    """
    Esta función hace el scraping y devuelve un diccionario con los resultados
    para que el Frontend los pueda mostrar.
    """
    resultados = {
        "status": "error",
        "mensaje": "",
        "stats": "",
        "descargadas": 0
    }

    with sync_playwright() as p:
        session_dir = "./browser_session"
        browser = p.chromium.launch_persistent_context(
            user_data_dir=session_dir,
            headless=True, # Lo ponemos en True para que el navegador no moleste visualmente al usuario de la app
            slow_mo=50,
            viewport={'width': 1280, 'height': 800}
        )
        
        page = browser.pages[0]
        try:
            page.goto(f"https://www.instagram.com/{usuario}/")
            page.wait_for_load_state("domcontentloaded")
            page.mouse.click(10, 10)
            page.wait_for_timeout(2000)

            # --- EXTRACCIÓN DE DATOS DEL PERFIL ---
            # Instagram guarda "X Followers, Y Following, Z Posts" en la etiqueta meta description
            meta_desc = page.locator('meta[name="description"]')
            if meta_desc.count() > 0:
                texto_meta = meta_desc.first.get_attribute("content")
                # Separamos las estadísticas de la biografía
                resultados["stats"] = texto_meta.split("-")[0].strip()
            else:
                resultados["stats"] = "Estadísticas privadas o no disponibles"

            # --- EXTRACCIÓN DE IMÁGENES ---
            page.wait_for_selector("main img", timeout=15000)
            page.mouse.wheel(0, 800)
            page.wait_for_timeout(2000)
            
            imagenes = page.query_selector_all("main img")
            
            target_folder = f"descargas_{usuario}"
            os.makedirs(target_folder, exist_ok=True)
            
            urls_validas = []
            for img in imagenes:
                url = img.get_attribute("src")
                if url and "http" in url and "150x150" not in url:
                    urls_validas.append(url)
                    if len(urls_validas) == cantidad_limite: # Usamos el límite que el usuario pidió
                        break
                        
            # Descargamos
            for i, img_url in enumerate(urls_validas):
                img_data = requests.get(img_url).content
                with open(f"{target_folder}/post_{i+1}.jpg", 'wb') as f:
                    f.write(img_data)
                time.sleep(1)
            
            # Éxito
            resultados["status"] = "success"
            resultados["mensaje"] = f"Se guardaron en la carpeta: {target_folder}"
            resultados["descargadas"] = len(urls_validas)
            
        except Exception as e:
            resultados["mensaje"] = f"Ocurrió un error: {str(e)}"
            
        finally:
            browser.close()
            
    return resultados