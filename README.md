# ART-MCP

A fun generator for custom rural landscapes as SVGs, built to understand how an MCP client and server work together.

## How it works

```mermaid
---
title: "Figure 1: MCP Art Server and Client interaction"
---
sequenceDiagram
    actor U as User
    participant C as client.py
    participant L as LLM (OpenRouter)
    participant S as server.py
    participant F as output/

    C->>S: Start server (stdio) and list tools
    S-->>C: create_landscape + input schema
    U->>C: "Draw a night landscape"
    C->>L: Prompt + tools
    L-->>C: Tool request
    C->>S: Call create_landscape
    S->>F: Save .svg and .md
    S-->>C: Tool result
    C->>L: Send result
    L-->>C: Final reply
    C-->>U: Files are ready
```

## Project structure

```text
ART-MCP/
├── art_mcp/
│   ├── client.py    # LLM and tool loop
│   ├── server.py    # FastMCP server and drawing code
│   └── output/      # generated .svg and .md files
├── pyproject.toml
└── uv.lock
```

## Setup

Requires [uv](https://docs.astral.sh/uv/) and an [OpenRouter](https://openrouter.ai) API key.

```bash
git clone https://github.com/<your-username>/ART-MCP.git
cd ART-MCP
uv sync
```

Create `art_mcp/.env`:

```text
OPENROUTER_API_KEY=sk-or-...
OPENROUTER_MODEL=<CUSTOM_MODEL_OPENROUTER>
```

## Usage

```bash
uv run art_mcp/client.py
```

The client starts the server itself. Type a request, or `quit` to exit.

```text
Draw a 1200x800 night landscape with 20 houses and 6 horses.
```

## Tool: `create_landscape`

| Parameter | Default | Notes |
|---|---|---|
| `width`, `height` | 800, 600 | 300–3000 and 250–2000 |
| `time_of_day` | `sunny` | `sunny` or `night` |
| `pines` | 15 | up to 200 |
| `mountains` | 3 | up to 3; a river appears if at least 1 |
| `houses` | 10 | up to 200 |
| `people` | 5 | up to 200 |
| `horses` | 4 | up to 200 |
| `filename` | `landscape` | reusing a name overwrites the files |

## Tool: `rgb_gradient_overlay`

Adds a random two-color gradient over an existing image using overlay blending.

| Parameter | Default | Notes |
|---|---|---|
| `image_path` | required | path to the input image; converted to RGB, so transparency is dropped |
| `opacity` | 0.3 | effect strength: 0 (none) to 1 (full); range is not enforced |

Colors and gradient direction (between horizontal and vertical) are random on every call.