#!/usr/bin/env python3
"""
Test script for secrets loading functionality
"""
import subprocess
import sys
import os
from pathlib import Path


def test_sops_decryption():
    """Test SOPS decryption directly"""
    print("\n=== Testing SOPS Decryption ===")

    sops_file = Path("secrets.enc.yaml")
    if not sops_file.exists():
        print("SKIP: secrets.enc.yaml not found")
        return None

    try:
        result = subprocess.run(
            ["sops", "--decrypt", "secrets.enc.yaml"],
            capture_output=True,
            text=True,
            check=True,
            timeout=10
        )
        print("PASS: SOPS decryption successful")
        print(f"Decrypted content preview:\n{result.stdout[:200]}...")
        return True
    except FileNotFoundError:
        print("SKIP: SOPS binary not found (install from https://github.com/getsops/sops)")
        return None
    except subprocess.CalledProcessError as e:
        print(f"FAIL: SOPS decryption failed: {e.stderr}")
        return False
    except Exception as e:
        print(f"FAIL: SOPS decryption error: {e}")
        return False


def test_secrets_loader():
    """Test SecretsLoader class"""
    print("\n=== Testing SecretsLoader ===")

    try:
        from secrets_loader import SecretsLoader

        loader = SecretsLoader()
        secrets = loader.load_secrets()

        if not secrets:
            print("WARN: No secrets loaded (expected if no secret source available)")
            print("      Make sure SOPS is encrypted, Vault is running, or .env exists")
            return None

        print(f"PASS: Loaded {len(secrets)} secrets from {loader.get_source()}")
        print(f"Secret keys: {list(secrets.keys())}")

        # Check required secrets
        required = ["API_SECRET", "DB_USERNAME", "DB_PASSWORD"]
        missing = [key for key in required if key not in secrets]

        if missing:
            print(f"WARN: Missing required secrets: {missing}")
            return None

        print("PASS: All required secrets present")
        return True

    except ImportError as e:
        print(f"FAIL: Cannot import secrets_loader: {e}")
        return False
    except Exception as e:
        print(f"FAIL: SecretsLoader error: {e}")
        return False


def test_vault_connection():
    """Test Vault connectivity"""
    print("\n=== Testing Vault Connection ===")

    vault_addr = os.getenv("VAULT_ADDR")
    vault_token = os.getenv("VAULT_TOKEN")

    if not vault_addr or not vault_token:
        print("SKIP: Vault not configured (VAULT_ADDR or VAULT_TOKEN missing)")
        return None

    try:
        import hvac
        client = hvac.Client(url=vault_addr, token=vault_token)

        if not client.is_authenticated():
            print("FAIL: Vault authentication failed")
            return False

        print(f"PASS: Vault connection successful to {vault_addr}")
        return True
    except ImportError:
        print("SKIP: hvac library not installed (pip install hvac)")
        return None
    except Exception as e:
        print(f"FAIL: Vault connection error: {e}")
        return False


def test_app_endpoints():
    """Test that the application can start and endpoints work"""
    print("\n=== Testing Application Endpoints ===")

    try:
        from fastapi.testclient import TestClient
        from app import app

        client = TestClient(app)

        # Test root endpoint
        response = client.get("/")
        if response.status_code != 200:
            print(f"FAIL: Root endpoint returned {response.status_code}")
            return False

        data = response.json()
        print(f"PASS: Root endpoint works")
        print(f"      Secrets source: {data.get('secrets_source', 'unknown')}")

        # Test health endpoint
        response = client.get("/health")
        if response.status_code != 200:
            print(f"FAIL: Health endpoint returned {response.status_code}")
            return False

        health_data = response.json()
        print(f"PASS: Health endpoint works")
        print(f"      Secrets loaded: {health_data.get('secrets_loaded', False)}")
        print(f"      Available secrets: {health_data.get('available_secrets', [])}")

        return True

    except ImportError as e:
        print(f"SKIP: Cannot import app or TestClient: {e}")
        return None
    except Exception as e:
        print(f"FAIL: Application test error: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("Secrets Management Test Suite")
    print("=" * 60)

    results = {
        "SOPS Decryption": test_sops_decryption(),
        "Secrets Loader": test_secrets_loader(),
        "Vault Connection": test_vault_connection(),
        "Application Endpoints": test_app_endpoints(),
    }

    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)

    for test_name, result in results.items():
        if result is True:
            status = "✓ PASS"
        elif result is False:
            status = "✗ FAIL"
        else:
            status = "○ SKIP"
        print(f"{status} {test_name}")

    # Exit with error if any test failed
    failed = sum(1 for result in results.values() if result is False)
    skipped = sum(1 for result in results.values() if result is None)
    passed = sum(1 for result in results.values() if result is True)

    print(f"\nTotal: {passed} passed, {failed} failed, {skipped} skipped")

    if failed > 0:
        print("\nSome tests failed. Please check the output above.")
        sys.exit(1)

    print("\nAll tests passed or skipped!")
    sys.exit(0)


if __name__ == "__main__":
    main()
