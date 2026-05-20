#!/bin/bash

# Dynamic absolute paths configuration
PROJECT_DIR="/home/salman/Documents/projects/call-agent-gemini-live"

# Function to check if the PyQt6 app is already running
is_running() {
    pgrep -f "ui_main.py" > /dev/null
}

if is_running; then
    echo "Call Agent desktop UI is already running."
    if command -v notify-send >/dev/null 2>&1; then
        notify-send "Gemini Live Agent" "Voice AI Command Center is already active in another window." --icon=dialog-information
    fi
else
    echo "Starting Call Agent desktop UI..."
    cd "$PROJECT_DIR"
    
    # Ensure virtual environment is up to date
    if [ ! -d ".venv" ]; then
        python3 -m venv .venv
        .venv/bin/pip install -r requirements.txt
    fi

    # Launch native PyQt6 app
    .venv/bin/python3 ui_main.py > agent_ui.log 2>&1
fi
