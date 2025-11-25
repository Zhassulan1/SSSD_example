import os
import json
from fastapi import FastAPI
from secrets_loader import get_secrets_loader, get_secret

app = FastAPI()

# Load secrets using cascading loader (SOPS → Vault → .env)
secrets_loader = get_secrets_loader()

# Read secrets from loader
API_SECRET = get_secret("API_SECRET", "default-secret")
DB_USERNAME = get_secret("DB_USERNAME", "default_user")
DB_PASSWORD = get_secret("DB_PASSWORD", "default_password")

# Read configuration from file
def load_config():
    try:
        with open("config.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"app_name": "MyApp", "version": "1.0"}

config = load_config()


@app.get("/")
def root():
    return {
        "message": f"Welcome to {config['app_name']}",
        "version": config["version"],
        "secret_length": len(API_SECRET),
        "secrets_source": secrets_loader.get_source() or "none"
    }


@app.get("/process")
def process_data():
    # Do something with the secret and config
    processed = f"{config['app_name']}-{API_SECRET[:4]}***"
    return {
        "processed": processed,
        "config": config,
        "db_user": DB_USERNAME
    }


@app.get("/health")
def health_check():
    """Health check endpoint showing secret loading status"""
    return {
        "status": "healthy",
        "secrets_loaded": bool(secrets_loader.secrets),
        "secrets_source": secrets_loader.get_source(),
        "available_secrets": list(secrets_loader.secrets.keys())
    }
