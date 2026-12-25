# Python, uv, VS Code, Git, Docker, WSL, Node.js and Ollama: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Windows: WSL 2 and Ubuntu (admin terminal, then restart)

```powershell
wsl --install -d Ubuntu-24.04
wsl --set-default-version 2
```

## 2. Windows: tools with winget

```powershell
winget install --id Git.Git -e
winget install --id Microsoft.VisualStudioCode -e
winget install --id OpenJS.NodeJS.LTS -e
winget install --id Docker.DockerDesktop -e
winget install --id Ollama.Ollama -e
```

## 3. Windows: uv and Python

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
uv python install 3.13
```

## 4. macOS: tools with Homebrew

```bash
brew install git node uv
brew install --cask visual-studio-code docker-desktop ollama-app
uv python install 3.13
```

## 5. Ubuntu / WSL: tools

```bash
sudo apt update && sudo apt install -y git curl
curl -LsSf https://astral.sh/uv/install.sh | sh
uv python install 3.13
# Node.js LTS: follow https://nodejs.org/en/download (nvm or the NodeSource repository)
```

## 6. Check everything

```bash
docker run --rm hello-world
ollama pull llama3.2:3b
uv run python check_toolchain.py
uv run pytest -q
```
