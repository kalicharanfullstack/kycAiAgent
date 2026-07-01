# MCP Deployment Helper

This folder contains helper resources for packaging the KYC AI agent for MCP deployment.

## Files

- `manifest.yaml`: MCP descriptor for the HTTP endpoint and runtime command.
- `deploy.sh`: helper script to build and push a Docker image.

## Usage

1. Set deployment variables:

```bash
export REGISTRY="docker.io/myorg"
export IMAGE_NAME="kyc-ai-agent"
export IMAGE_TAG="latest"
```

2. Build and push the image from the `mcp/` folder:

```bash
cd mcp
./deploy.sh
```

3. Configure your MCP environment to pass runtime variables:

- `LLM_PROVIDER` (optional, e.g. `langsmith` or `langgraph`)
- `LANGGRAPH_API_KEY`
- `LANGSMITH_API_KEY`
- `POPPLER_PATH`

4. Update `manifest.yaml` fields to match your platform if required.
