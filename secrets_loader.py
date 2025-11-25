"""
Secrets loader with cascading fallback strategy:
1. SOPS-encrypted secrets (priority)
2. HashiCorp Vault (if configured)
3. Plain .env file (fallback)
"""
import os
import subprocess
import logging
from pathlib import Path
from typing import Dict, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SecretsLoader:
    """Unified secrets loader supporting SOPS, Vault, and .env fallback"""

    def __init__(self):
        self.secrets: Dict[str, str] = {}
        self._load_order = ["sops", "vault", "dotenv"]
        self._source = None

    def load_secrets(self) -> Dict[str, str]:
        """Load secrets using cascading fallback strategy"""

        for method in self._load_order:
            try:
                if method == "sops":
                    secrets = self._load_from_sops()
                    if secrets:
                        logger.info("Loaded secrets from SOPS")
                        self.secrets.update(secrets)
                        self._source = "sops"
                        return self.secrets

                elif method == "vault":
                    secrets = self._load_from_vault()
                    if secrets:
                        logger.info("Loaded secrets from Vault")
                        self.secrets.update(secrets)
                        self._source = "vault"
                        return self.secrets

                elif method == "dotenv":
                    secrets = self._load_from_dotenv()
                    if secrets:
                        logger.info("Loaded secrets from .env file")
                        self.secrets.update(secrets)
                        self._source = "dotenv"
                        return self.secrets

            except Exception as e:
                logger.warning(f"Failed to load from {method}: {e}")
                continue

        logger.error("No secrets loaded from any source!")
        return self.secrets

    def _load_from_sops(self) -> Optional[Dict[str, str]]:
        """Load secrets from SOPS-encrypted YAML file"""
        sops_file = Path("secrets.enc.yaml")

        if not sops_file.exists():
            logger.debug(f"SOPS file not found: {sops_file}")
            return None

        try:
            # Use SOPS CLI to decrypt
            result = subprocess.run(
                ["sops", "--decrypt", str(sops_file)],
                capture_output=True,
                text=True,
                check=True,
                timeout=10
            )

            # Parse decrypted YAML
            import yaml
            secrets = yaml.safe_load(result.stdout)

            if not secrets or not isinstance(secrets, dict):
                logger.warning("SOPS file is empty or invalid")
                return None

            # Normalize keys to uppercase for environment variable compatibility
            normalized = {
                key.upper(): str(value)
                for key, value in secrets.items()
                if not key.startswith('sops')  # Skip SOPS metadata
            }

            return normalized

        except subprocess.CalledProcessError as e:
            logger.error(f"SOPS decryption failed: {e.stderr}")
            return None
        except subprocess.TimeoutExpired:
            logger.error("SOPS decryption timed out")
            return None
        except FileNotFoundError:
            logger.error("SOPS binary not found. Install: https://github.com/getsops/sops")
            return None
        except Exception as e:
            logger.error(f"SOPS loading error: {e}")
            return None

    def _load_from_vault(self) -> Optional[Dict[str, str]]:
        """Load secrets from HashiCorp Vault"""
        vault_addr = os.getenv("VAULT_ADDR")
        vault_token = os.getenv("VAULT_TOKEN")
        vault_path = os.getenv("VAULT_SECRET_PATH", "secret/myapp")

        if not vault_addr or not vault_token:
            logger.debug("Vault credentials not configured")
            return None

        try:
            import hvac

            # Initialize Vault client
            client = hvac.Client(
                url=vault_addr,
                token=vault_token
            )

            # Check if authenticated
            if not client.is_authenticated():
                logger.error("Vault authentication failed")
                return None

            # Parse the path to extract mount point and secret path
            # Format: secret/data/myapp or secret/myapp
            if "/data/" in vault_path:
                # KV v2 path already includes /data/
                parts = vault_path.split("/data/", 1)
                mount_point = parts[0].replace("/", "")
                secret_path = parts[1]
            else:
                # Assume KV v2 and add /data/
                parts = vault_path.split("/", 1)
                mount_point = parts[0]
                secret_path = parts[1] if len(parts) > 1 else "myapp"

            # Read secrets from KV v2 engine
            response = client.secrets.kv.v2.read_secret_version(
                path=secret_path,
                mount_point=mount_point
            )

            secrets = response['data']['data']

            # Normalize keys to uppercase
            normalized = {
                key.upper(): str(value)
                for key, value in secrets.items()
            }

            return normalized

        except ImportError:
            logger.error("hvac library not installed: pip install hvac")
            return None
        except Exception as e:
            logger.error(f"Vault loading error: {e}")
            return None

    def _load_from_dotenv(self) -> Optional[Dict[str, str]]:
        """Load secrets from .env file (fallback)"""
        env_file = Path(".env")

        if not env_file.exists():
            logger.debug(".env file not found")
            return None

        try:
            from dotenv import dotenv_values
            secrets = dotenv_values(".env")

            # Filter out empty values and normalize to uppercase
            filtered = {
                key.upper(): value
                for key, value in secrets.items()
                if value
            }

            return filtered

        except Exception as e:
            logger.error(f".env loading error: {e}")
            return None

    def get(self, key: str, default: Optional[str] = None) -> str:
        """Get a secret by key with optional default"""
        return self.secrets.get(key.upper(), default)

    def get_source(self) -> Optional[str]:
        """Get the source from which secrets were loaded"""
        return self._source

    def __getitem__(self, key: str) -> str:
        """Dictionary-style access"""
        return self.secrets[key.upper()]


# Singleton instance
_loader = None

def get_secrets_loader() -> SecretsLoader:
    """Get or create the singleton secrets loader"""
    global _loader
    if _loader is None:
        _loader = SecretsLoader()
        _loader.load_secrets()
    return _loader


def get_secret(key: str, default: Optional[str] = None) -> str:
    """Convenience function to get a single secret"""
    loader = get_secrets_loader()
    return loader.get(key, default)
