# oc-cc-proxy

Use Claude Code with [OpenCode Go](https://opencode.ai/docs/zh-cn/go/) or [OpenCode Zen](https://opencode.ai/docs/zh-cn/zen/).

A proxy server that translates Anthropic API format to OpenAI-compatible format via LiteLLM, routing requests through OpenCode's API gateway.

## Quick Start

### Prerequisites

- [uv](https://github.com/astral-sh/uv) installed
- OpenCode API key from [opencode.ai/auth](https://opencode.ai/auth)

### Setup

1. **Clone and install**:
   ```bash
   git clone <your-repo>
   cd claude-code-proxy
   cp .env.example .env
   uv sync
   ```

2. **Edit `.env`** with your API key and preferred provider:
   ```dotenv
   ZEN_API_KEY="gogai_..."
   PREFERRED_PROVIDER="openzen"
   BIG_MODEL="deepseek-v4-flash-free"
   SMALL_MODEL="deepseek-v4-flash-free"
   ```

3. **Run the server**:
   ```bash
   ./start.sh
   # or: uv run python server.py
   ```
   Server starts on port **3456** by default (configurable via `PORT` env var).

### Run as System Service (Auto-Start on Boot)

Install and enable the systemd service for automatic startup:

```bash
sudo cp oc-cc-proxy.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable oc-cc-proxy
sudo systemctl start oc-cc-proxy
```

Manage the service:

```bash
systemctl status oc-cc-proxy    # Check status
systemctl stop oc-cc-proxy      # Stop
systemctl restart oc-cc-proxy   # Restart
journalctl -u oc-cc-proxy -f    # View logs
```

### Using with Claude Code

```bash
ANTHROPIC_BASE_URL=http://localhost:3456 claude
```

## Configuration

### OpenCode Go (Subscription)

Subscribe for $5 first month, then $10/month. Access to curated open-source models.

```dotenv
OPENGOGO_API_KEY="gogai_..."
PREFERRED_PROVIDER="opencode-go"
BIG_MODEL="deepseek-v4-pro"
SMALL_MODEL="deepseek-v4-flash"
```

Available Go models: `deepseek-v4-flash`, `deepseek-v4-pro`, `kimi-k2.5`, `kimi-k2.6`, `glm-5`, `glm-5.1`, `mimo-v2.5`, `mimo-v2.5-pro`, `minimax-m2.5`, `minimax-m2.7`, `qwen3.5-plus`, `qwen3.6-plus`.

### OpenCode Zen (Pay-Per-Use)

Add billing info at [opencode.ai/auth](https://opencode.ai/auth). Pay per token.

```dotenv
ZEN_API_KEY="gogai_..."
PREFERRED_PROVIDER="openzen"
BIG_MODEL="deepseek-v4-flash-free"
SMALL_MODEL="deepseek-v4-flash-free"
```

Available Zen models (OpenAI chat-compatible): `deepseek-v4-flash-free`, `minimax-m2.5-free`, `big-pickle`, `qwen3.6-plus`, `qwen3.5-plus`, `minimax-m2.7`, `minimax-m2.5`, `glm-5.1`, `glm-5`, `kimi-k2.5`, `kimi-k2.6`, `gpt-5.4-mini`, `gpt-5.4-nano`, and more.

### Fallback

For models that don't match haiku/sonnet (e.g. `claude-opus-4-7`), set `ANTHROPIC_API_KEY` as fallback:

```dotenv
ANTHROPIC_API_KEY="sk-ant-..."
```

## Model Mapping

| Client Request | Mapped To |
|---|---|
| `claude-sonnet-...` | `BIG_MODEL` via OpenCode |
| `claude-haiku-...` | `SMALL_MODEL` via OpenCode |
| Other models | `BIG_MODEL` via OpenCode (or Anthropic fallback) |

## How It Works

1. Receives requests in Anthropic API format
2. Translates to OpenAI format via LiteLLM
3. Sends to OpenCode API (`/zen/go/v1` or `/zen/v1`)
4. Converts response back to Anthropic format
5. Returns to Claude Code client

Supports both streaming and non-streaming responses.
