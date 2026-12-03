
import os
from pathlib import Path
from pymongo import MongoClient
from dotenv import load_dotenv

# Chargement de la configuration
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# Paramètres de connexion
MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB = os.getenv("MONGO_DB")

# Connexion au serveur MongoDB
client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

# Sélection de la base de données
db = client[MONGO_DB]

# Test de connexion
if __name__ == "__main__":
    try:
        client.admin.command("ping")
        print("Connexion MongoDB reussie !")
        print("Base de donnees :", db.name)

    except Exception as e:
        print("Erreur de connexion :", e)
