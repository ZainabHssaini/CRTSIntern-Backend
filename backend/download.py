# download.py
import os
import aiohttp
import logging
import requests
import urllib.parse
from datetime import datetime


logger = logging.getLogger(__name__)

ASF_SEARCH_URL = "https://api.daac.asf.alaska.edu/services/search/param"

async def download_sentinel_images(aoi_wkt: str, date_start: str, date_end: str, processing_level: str = "GRD"):
    """
    Télécharge les liens des images Sentinel-1 depuis ASF pour la zone et la période données.
    - aoi_wkt : POLYGON WKT (lon lat, lon lat, ...)
    - date_start, date_end : YYYY-MM-DD
    - processing_level : "GRD" ou "SLC"
    """

    # Vérifier et nettoyer le WKT
    aoi_wkt = aoi_wkt.strip()
    if not aoi_wkt.upper().startswith("POLYGON"):
        raise ValueError("Le WKT doit commencer par POLYGON(...)")
    
    # Dates en ISO 8601
    start = datetime.strptime(date_start, "%Y-%m-%d").strftime("%Y-%m-%dT00:00:00Z")
    end = datetime.strptime(date_end, "%Y-%m-%d").strftime("%Y-%m-%dT23:59:59Z")

    params = {
        "platform": "Sentinel-1",
        "processingLevel": processing_level,
        "beamMode": "IW",
        "start": start,
        "end": end,
        "intersectsWith": aoi_wkt,
        "output": "json"
    }

    logger.info(f"ASF API search: {processing_level} | {start} -> {end} | WKT: {aoi_wkt}")

    response = requests.get(ASF_SEARCH_URL, params=params, timeout=60)  # 60 secondes

    if response.status_code != 200:
        raise Exception(f"Erreur ASF API : {response.status_code} - {response.text}")

    data = response.json()

    # Ici, on récupère la liste réelle des produits
    results_list = data.get("results", [])
    if not results_list:
        logger.warning(f"Aucune image trouvée pour {processing_level} sur cette zone/période")
        return []

    # Récupérer les liens de téléchargement
    download_links = []
    for item in results_list:
        download_url = item.get("downloadUrl")
        if download_url:
            download_links.append(download_url)
        else:
            product_name = item.get("productName", "Unknown")
            logger.warning(f"Aucun downloadUrl pour le produit {product_name}")

    logger.info(f"{len(download_links)} images trouvées pour {processing_level}")
    return download_links


async def download_file(session: aiohttp.ClientSession, url: str, filename: str) -> str:
    """
    Télécharge un fichier individuel depuis ASF
    """
    try:
        # Créer dossier de téléchargement
        download_dir = "downloads"
        os.makedirs(download_dir, exist_ok=True)
        filepath = os.path.join(download_dir, filename)

        logger.info(f"Téléchargement de {url} vers {filepath}")
        async with session.get(url) as response:
            if response.status == 200:
                total_size = int(response.headers.get('content-length', 0))
                downloaded = 0
                with open(filepath, 'wb') as f:
                    async for chunk in response.content.iter_chunked(8192):
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            percent = (downloaded / total_size) * 100
                            logger.info(f"Progression: {percent:.1f}%")
                logger.info(f"Fichier téléchargé: {filepath}")
                return filepath
            else:
                logger.error(f"Échec du téléchargement: {response.status}")
    except Exception as e:
        logger.error(f"Erreur téléchargement {filename}: {e}")
    return None
