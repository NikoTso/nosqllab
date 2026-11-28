import os

from pymongo import MongoClient


def obter_banco():
    uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
    nome = os.environ.get("MONGO_DB", "aprendamais")
    cliente = MongoClient(uri)
    return cliente[nome]
