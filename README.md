# Chask

Terminal AI chat client using free providers. No API keys required.

## Features

- Free AI models via PollinationsAI (DeepSeek, Mistral, Llama, Qwen)
- Conversation memory within sessions
- SQLite storage with full-text search
- Rich markdown rendering
- Chat management: list, search, rename, delete, export

## Installation

### Arch Linux

```bash
# Install Python if needed
sudo pacman -S python python-pip

# Clone and install
git clone https://github.com/endorpheus/chask.git
cd chask
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

### Debian/Ubuntu

```bash
# Install Python if needed
sudo apt update && sudo apt install python3 python3-pip python3-venv

# Clone and install
git clone https://github.com/endorpheus/chask.git
cd chask
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

```bash
# Activate venv first
source .venv/bin/activate

# Start chat
chask

# Options
chask --list              # List recent chats
chask -c <id>             # Continue a chat
chask -p g4f -m deepseek  # Specify provider/model
chask --search <query>    # Search chats
```

## Commands

| Command | Description |
|---------|-------------|
| `/new` | Start new chat |
| `/list [page]` | List chats |
| `/search <query>` | Search chat content |
| `/continue <id>` | Continue a chat |
| `/rename <id> <title>` | Rename a chat |
| `/delete <ids>` | Delete chats (supports: 1 2 3, 1-5, all) |
| `/export [format]` | Export chat (md/json/txt) |
| `/provider list` | List available providers |
| `/provider model <name>` | Switch model |
| `/about` | Show app info |
| `/help` | Show commands |
| `/exit` | Exit |

## Available Models

- `deepseek` (default)
- `mistral`
- `llama`
- `qwen`

## Requirements

- Python 3.10+
- See `pyproject.toml` for dependencies

## License

MIT

## Author

Ryon Shane Hall
