import os
import json
from fastapi import FastAPI
from dotenv import load_dotenv

app = FastAPI()

load_dotenv()

# Read secret from environment
API_SECRET = os.getenv("API_SECRET", "default-secret")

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
        "secret_length": len(API_SECRET)
    }


@app.get("/process")
def process_data():
    # Do something with the secret and config
    processed = f"{config['app_name']}-{API_SECRET[:4]}***"
    return {
        "processed": processed,
        "config": config
    }
