resource "azurerm_key_vault_secret" "cocktails_embedding_agent_oauth_client_secret" {
  name         = "cocktails-embedding-agent-oauth-client-secret"
  value        = "n/a"
  key_vault_id = data.azurerm_key_vault.cocktails_onprem_keyvault.id

  lifecycle {
    ignore_changes = [value]
  }

  tags = local.tags
}

# The prod Zitadel instance's client secret for the cloudsync (prod-connected) deployment. The value is filled in by
# `make zitadel-publish-secrets ENV=prd` in cezzis-com-cocktails-auth.
resource "azurerm_key_vault_secret" "cocktails_embedding_agent_oauth_client_secret_prd" {
  name         = "cocktails-embedding-agent-oauth-client-secret-prd"
  value        = "n/a"
  key_vault_id = data.azurerm_key_vault.cocktails_onprem_keyvault.id

  lifecycle {
    ignore_changes = [value]
  }

  tags = local.tags
}