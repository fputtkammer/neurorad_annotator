#!/bin/bash
# Launcher for macOS: installs uv if needed, then starts the Streamlit app.

# Always run from the folder this script lives in
cd "$(dirname "$0")" || exit 1

# uv's default install locations (current and older versions)
export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"

if command -v uv >/dev/null 2>&1; then
    echo "uv found: $(command -v uv)"
else
    echo "uv not found. Installing uv..."
    if ! curl -LsSf https://astral.sh/uv/install.sh | sh; then
        echo "Failed to install uv. Check your internet connection and try again."
        read -r -p "Press Enter to close..."
        exit 1
    fi
    # Make the freshly installed uv available in this session
    export PATH="$HOME/.local/bin:$PATH"
    if ! command -v uv >/dev/null 2>&1; then
        echo "uv was installed but could not be found on PATH."
        read -r -p "Press Enter to close..."
        exit 1
    fi
fi

# Skip Streamlit's first-run email prompt
if [ ! -f "$HOME/.streamlit/credentials.toml" ]; then
    mkdir -p "$HOME/.streamlit"
    printf '[general]\nemail = ""\n' > "$HOME/.streamlit/credentials.toml"
fi

echo "Starting the app (first run may take a minute while dependencies download)..."
uv run --frozen streamlit run app.py

# Keep the window open if something went wrong
if [ $? -ne 0 ]; then
    read -r -p "The app stopped with an error. Press Enter to close..."
fi
