# SSSD Example Project

A FastAPI application with integrated secrets management using SOPS and HashiCorp Vault.

## Features

- FastAPI web framework
- Cascading secrets management (SOPS → Vault → .env)
- GPG-based encryption for local development (SOPS)
- HashiCorp Vault integration for production
- Comprehensive testing suite
- Health check endpoint

## Quick Start

### Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

### Using SOPS (Recommended for Local Development)

```bash
# 1. Setup SOPS (first time only)
# - Install SOPS: https://github.com/getsops/sops#installation
# - Generate GPG key: gpg --full-generate-key
# - Update .sops.yaml with your GPG fingerprint
# - Encrypt secrets: sops --encrypt --in-place secrets.enc.yaml

# 2. Run application
uvicorn app:app --reload
```

### Using Vault (Production/Team)

```bash
# 1. Start Vault
docker run -d --name vault-dev -p 8200:8200 \
  -e VAULT_DEV_ROOT_TOKEN_ID="dev-root-token" \
  hashicorp/vault:latest

# 2. Configure Vault
export VAULT_ADDR="http://127.0.0.1:8200"
export VAULT_TOKEN="dev-root-token"

# 3. Store secrets
vault kv put secret/myapp \
  api_secret="your-secret" \
  db_username="user" \
  db_password="password"

# 4. Run application
uvicorn app:app --reload
```

### Using .env (Fallback)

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
- `GET /docs` - Auto-generated API documentation

## Testing

```bash
# Run test suite
python test_secrets.py

# Test API endpoints
curl http://localhost:8000/
curl http://localhost:8000/health
curl http://localhost:8000/process
```

## Secrets Management

This application uses a **cascading secrets management system** with priority:

1. **SOPS** (GPG-encrypted) - Priority 1, for local development
2. **HashiCorp Vault** - Priority 2, for production/team environments
3. **.env file** - Priority 3, fallback for development

### Secrets Loaded

- `API_SECRET` - Main API secret key
- `DB_USERNAME` - Database username
- `DB_PASSWORD` - Database password

### How It Works

The application automatically tries to load secrets in order:

1. If `secrets.enc.yaml` exists and is encrypted → use SOPS
2. Else if `VAULT_ADDR` and `VAULT_TOKEN` are set → use Vault
3. Else if `.env` file exists → use .env
4. Else use default values

Check which source is active:
```bash
curl http://localhost:8000/health
```

## Documentation

- [SECRETS_MANAGEMENT.md](SECRETS_MANAGEMENT.md) - Complete secrets management guide
- [API Documentation](http://localhost:8000/docs) - Auto-generated when app is running

## Project Structure

```
example_proj/
├── app.py                     # Main FastAPI application
├── secrets_loader.py          # Unified secrets loader (SOPS/Vault/.env)
├── test_secrets.py           # Testing suite
├── config.json               # Application configuration
├── requirements.txt          # Python dependencies
├── .sops.yaml               # SOPS configuration
├── secrets.enc.yaml         # Encrypted secrets (safe to commit)
├── .env.example             # Example environment variables
├── .env.vault               # Vault configuration (gitignored)
├── .gitignore               # Git ignore patterns
├── SECRETS_MANAGEMENT.md    # Detailed secrets guide
└── README.md                # This file
```

## Environment Variables

### SOPS (no env vars needed)
- Configured via `.sops.yaml` and GPG keys

### Vault
- `VAULT_ADDR` - Vault server address (e.g., http://127.0.0.1:8200)
- `VAULT_TOKEN` - Authentication token
- `VAULT_SECRET_PATH` - Path to secrets (default: secret/data/myapp)

### Application Secrets
- `API_SECRET` - Main API secret key
- `DB_USERNAME` - Database username
- `DB_PASSWORD` - Database password

## Security Notes

- Never commit unencrypted secrets
- `secrets.enc.yaml` (encrypted) is safe to commit
- `.env` and `.env.vault` are gitignored
- Use different secrets for dev/staging/production
- See [SECRETS_MANAGEMENT.md](SECRETS_MANAGEMENT.md) for best practices

## Next Steps

1. **For local development:**
   - Set up SOPS with GPG encryption
   - See [SECRETS_MANAGEMENT.md](SECRETS_MANAGEMENT.md) for detailed setup

2. **For team collaboration:**
   - Set up shared Vault instance
   - Share GPG keys securely with team

3. **For production:**
   - Deploy Vault in production mode
   - Use limited Vault tokens (not root)
   - Enable TLS and audit logging

## License

MIT