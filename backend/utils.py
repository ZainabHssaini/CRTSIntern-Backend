import logging
import json
from datetime import datetime
from typing import Any

def setup_logging(log_level: str = "INFO"):
    """
    Configure le système de logging
    """
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("insar_analysis.log"),
            logging.StreamHandler()
        ]
    )

def json_serializer(obj: Any) -> str:
    """
    Sérialiseur JSON pour les types non standards
    """
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")

def create_response(status: str, message: str, data: dict = None) -> dict:
    """
    Crée une réponse JSON standardisée
    """
    response = {
        "status": status,
        "message": message,
        "timestamp": datetime.now().isoformat()
    }
    
    if data:
        response["data"] = data
    
    return response