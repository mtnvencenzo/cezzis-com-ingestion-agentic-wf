# Cocktails Embedding Agent

[Back to main README](../README.md)

The embedding agent consumes chunked cocktail content from Kafka and forwards it to the AI Search embeddings API.

## What It Does

- Consumes `CocktailChunkingModel` messages from Kafka.
- Filters empty chunks before processing.
- Sends the cocktail's locale (`cocktail_model.locale`) as the embedding request `locale` and as `Accept-Language`, so vectors are stored per language. Messages without a locale are rejected.
- Maps chunk payloads into the generated AI Search request models.
- Authenticates with OAuth machine-to-machine tokens.
- Calls the AI Search embeddings endpoint with both bearer auth and `X-Key`.

## AI Integration

This service is AI-adjacent rather than model-hosting.

- It does not run a local embedding model from this repository.
- It sends content to the AI Search API endpoint at `/api/v1/search/embeddings`.
- The embedding request includes structured cocktail metadata and categorized chunks.
- Authentication uses `cezzis-oauth`, `authlib`, and an API key.

That means the model implementation lives behind the AI Search service, while this agent is responsible for event ingestion, request shaping, and authenticated delivery.

Cocktails API glassware values are passed through as strings to the AI Search API. Deploy the AI Search API
with string glassware support before deploying this version of the embedding agent.

## Runtime Stack

- Python 3.12
- Poetry
- Pydantic Settings
- Kafka via `confluent-kafka` and `cezzis-kafka`
- OpenTelemetry via `cezzis-otel`
- HTTPX
- OAuth via `cezzis-oauth` and `authlib`
- Mediatr
- Injector

## Configuration

Configuration is loaded from `.env`, `.env.${ENV}`, and for AI Search options also `.env.loc`.

Core settings:

- `KAFKA_BOOTSTRAP_SERVERS`
- `KAFKA_CONSUMER_GROUP`
- `EMBEDDING_AGENT_ENABLED` (when `false` the agent stays running but idle and does not read from the queue; restart the pod to apply a change)
- `EMBEDDING_AGENT_KAFKA_TOPIC_NAME`
- `EMBEDDING_AGENT_KAFKA_NUM_CONSUMERS`
- `EMBEDDING_AGENT_KAFKA_MAX_POLL_INTERVAL_MS`
- `EMBEDDING_AGENT_KAFKA_AUTO_OFFSET_RESET`
- `AISEARCH_API_BASE_URL`
- `AISEARCH_API_TIMEOUT_SECONDS`
- `AISEARCH_API_KEY`
- `OAUTH_PROVIDER` (`auth0`, the default, or `zitadel`)
- `OAUTH_DOMAIN`
- `OAUTH_CLIENT_ID`
- `OAUTH_AUDIENCE` (the API identifier for Auth0, the id of the AI Search project for Zitadel)
- `OAUTH_WRITE_EMBEDDINGS_SCOPE` (Auth0 only; leave it empty for Zitadel, where the service account's `write:embeddings` role on the AI Search project grants the access)

The checked-in local config points the agent at the Cezzis AI Search service and uses `write:embeddings` as the configured OAuth scope (Auth0).

## Getting Started

### Prerequisites
- Python 3.12 through 3.14
- Poetry for dependency management
- Access to the local Kubernetes and Dapr development environment when using the recommended debug workflow

### Install Poetry

Install Poetry once for your Ubuntu user. You can run these commands from any directory:

```bash
sudo apt update
sudo apt install -y pipx
pipx ensurepath
```

Open a new terminal, then install Poetry and verify it:

```bash
pipx install poetry
poetry --version
```

`pipx` keeps Poetry and its own dependencies separate from the system Python and from project dependencies.

### Installation

Run the following commands from this repository's root directory, where `pyproject.toml` is located:

```bash
cd ~/Github/cezzis-com-accounts-api
poetry config virtualenvs.in-project true
poetry env use python3
```

This creates a separate `.venv` directory in the repository. Repeat these project setup commands for each Poetry repository; do not repeat the Poetry installation.

Install dependencies using the standard repository workflow:

```bash
make install
```

## CI/CD

The workflow at `.github/workflows/embedding-agent-cicd.yaml`:

- computes a semantic version with GitVersion
- runs build and tests through a shared Python workflow
- builds and pushes the container image to Azure Container Registry
- applies Terraform from `embedding-agent/.iac/terraform`
- creates a release on `main`

Published image repository:

- `acrveceusgloshared001.azurecr.io/cocktailsingestionembeddingagent`

## Deployment

This service is deployed with Argo CD and Kubernetes manifests under `.iac/`.

### CloudSync

Deploy:

```bash
kubectl apply -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-ingestion-agentic-wf/refs/heads/main/embedding-agent/.iac/argocd/cezzis-cocktails-embedding-agent-cloudsync.yaml
kubectl apply -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-ingestion-agentic-wf/refs/heads/main/embedding-agent/.iac/argocd/image-updater-cloudsync.yaml
```

Remove:

```bash
kubectl delete -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-ingestion-agentic-wf/refs/heads/main/embedding-agent/.iac/argocd/cezzis-cocktails-embedding-agent-cloudsync.yaml
kubectl delete -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-ingestion-agentic-wf/refs/heads/main/embedding-agent/.iac/argocd/image-updater-cloudsync.yaml
```

### Local

Deploy:

```bash
kubectl apply -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-ingestion-agentic-wf/refs/heads/main/embedding-agent/.iac/argocd/cezzis-cocktails-embedding-agent-loc.yaml
kubectl apply -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-ingestion-agentic-wf/refs/heads/main/embedding-agent/.iac/argocd/image-updater-loc.yaml
```

Remove:

```bash
kubectl delete -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-ingestion-agentic-wf/refs/heads/main/embedding-agent/.iac/argocd/cezzis-cocktails-embedding-agent-loc.yaml
kubectl delete -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-ingestion-agentic-wf/refs/heads/main/embedding-agent/.iac/argocd/image-updater-loc.yaml
```