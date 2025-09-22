# from fastapi import FastAPI, HTTPException
# from pydantic import BaseModel
# import uvicorn

# # Import des modules locaux
# from download import download_sentinel_images
# from process import process_images

# from dotenv import load_dotenv
# import os

# # Charger le fichier .env automatiquement
# load_dotenv()

# # Création de l'application FastAPI
# app = FastAPI(
#     title="CRTS-CoherenceMap Backend",
#     description="Backend API pour l'analyse de cohérence SAR (Sentinel-1)",
#     version="1.0"
# )

# # Route de test
# @app.get("/")
# def read_root():
#     return {"message": "Backend opérationnel ✅"}

# # Modèle pour valider les données reçues
# class AnalyseRequest(BaseModel):
#     aoi_wkt: str  # Zone d'étude en WKT (POLYGON(...))
#     date_avant: str  # Format attendu : YYYY-MM-DD
#     date_apres: str  # Format attendu : YYYY-MM-DD

# # Endpoint principal pour lancer l'analyse
# @app.post("/api/analyse")
# async def analyse_zone(data: AnalyseRequest):
#     """
#     Workflow :
#     1. Télécharge les images Sentinel-1 correspondant à la zone (WKT) et aux dates fournies
#     2. Calcule la cohérence et retourne le résultat
#     """
#     try:
#         # 1. Téléchargement des images Sentinel en utilisant le polygone WKT
#         image_paths = await download_sentinel_images(
#             aoi_wkt=data.aoi_wkt,
#             date_start=data.date_avant,
#             date_end=data.date_apres,
#             processing_level="GRD"  # ou "SLC" selon le type de produit

#         )

#         # Vérification si aucune image n'a été téléchargée
#         if not image_paths:
#             raise HTTPException(status_code=404, detail="Aucune image Sentinel trouvée pour cette zone/période.")

#         # 2. Traitement des images (calcul de cohérence)
#         result = await process_images(image_paths)

#         return {"status": "success", "result": result}

#     except HTTPException as e: 
#         raise e  # Relancer l'erreur telle quelle (404 ou autre)
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Erreur interne : {str(e)}")

# # Point d'entrée pour lancer le serveur si exécuté en script
# if __name__ == "__main__":
#     uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

# Import des modules locaux
from download import download_sentinel_images
from process import process_images

from dotenv import load_dotenv
import os

# Charger le fichier .env automatiquement
load_dotenv()

# Création de l'application FastAPI
app = FastAPI(
    title="CRTS-CoherenceMap Backend",
    description="Backend API pour l'analyse de cohérence SAR (Sentinel-1)",
    version="1.0"
)

# Route de test
@app.get("/")
def read_root():
    return {"message": "Backend opérationnel ✅"}

# Modèle pour valider les données reçues
class AnalyseRequest(BaseModel):
    aoi_wkt: str          # Zone d'étude en WKT (POLYGON(...))
    date_avant: str       # Format attendu : YYYY-MM-DD
    date_apres: str       # Format attendu : YYYY-MM-DD

# Endpoint principal pour lancer l'analyse
@app.post("/api/analyse")
async def analyse_zone(data: AnalyseRequest):
    """
    Workflow :
    1. Télécharge les images Sentinel-1 correspondant à la zone (WKT) et aux dates fournies
    2. Calcule la cohérence et retourne le résultat
    """
    try:
        # 1️⃣ Essayer d'abord en GRD
        image_paths = await download_sentinel_images(
            aoi_wkt=data.aoi_wkt,
            date_start=data.date_avant,
            date_end=data.date_apres,
            processing_level="GRD"
        )

        # 2️⃣ Si aucune image GRD trouvée, essayer SLC
        if not image_paths:
            image_paths = await download_sentinel_images(
                aoi_wkt=data.aoi_wkt,
                date_start=data.date_avant,
                date_end=data.date_apres,
                processing_level="SLC"
            )

        # Vérification si aucune image n'a été téléchargée
        if not image_paths:
            raise HTTPException(status_code=404, detail="Aucune image Sentinel trouvée pour cette zone/période.")

        # 3️⃣ Traitement des images (calcul de cohérence)
        result = await process_images(image_paths)

        return {"status": "success", "result": result}

    except HTTPException as e: 
        raise e  # Relancer l'erreur telle quelle (404 ou autre)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur interne : {str(e)}")

# Point d'entrée pour lancer le serveur si exécuté en script
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
