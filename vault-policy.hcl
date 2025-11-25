# Vault policy for application secrets
# This policy grants read-only access to application secrets
#
# Usage:
#   vault policy write myapp-policy vault-policy.hcl
#   vault token create -policy=myapp-policy -ttl=24h

# Allow reading secrets from the myapp path
path "secret/data/myapp" {
  capabilities = ["read"]
}

path "secret/data/myapp/*" {
  capabilities = ["read"]
}

# Allow listing secrets (optional, useful for debugging)
path "secret/metadata/myapp" {
  capabilities = ["list", "read"]
}

path "secret/metadata/myapp/*" {
  capabilities = ["list", "read"]
}

# Deny all other paths
path "*" {
  capabilities = ["deny"]
}
