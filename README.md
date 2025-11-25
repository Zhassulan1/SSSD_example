# SSSD Example Project

A FastAPI application with integrated secrets management using SOPS and HashiCorp Vault.



### Installation

Install dependencies
```bash
pip install -r requirements.txt
```

### Using SOPS

```bash
# 1. Setup SOPS (first time only)
# - Install SOPS: https://github.com/getsops/sops#installation
# - Generate GPG key: gpg --full-generate-key
# - Update .sops.yaml with your GPG fingerprint
# - Encrypt secrets: sops --encrypt --in-place secrets.enc.yaml

# 2. Run application
uvicorn app:app --reload
```

### Using Vault

```bash
# 1. Start Vault
docker run -d --name vault-dev -p 8200:8200 \
  -e VAULT_DEV_ROOT_TOKEN_ID="dev-root-token" \
  hashicorp/vault:latest

# 2. Configure Vault
export VAULT_ADDR="http://127.0.0.1:8200"
export VAULT_TOKEN="dev-root-token"

# 3. Store secrets (you need to have vault in your desktop)
vault kv put secret/myapp \
  api_secret="your-secret" \
  db_username="user" \
  db_password="password"

# 4. Run application
uvicorn app:app --reload
```

### Using .env

```bash
# 1. Create .env file (or use existing)
echo "API_SECRET=my-secret" > .env
echo "DB_USERNAME=user" >> .env
echo "DB_PASSWORD=password" >> .env

# 2. Run application
uvicorn app:app --reload
```

## API Endpoints

- `GET /` - Welcome message with app info
- `GET /health` - Health check showing secrets status
- `GET /process` - Process data using secrets and config

