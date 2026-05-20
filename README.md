# 🎙️ Call Agent Gemini Live

A native desktop Voice AI sandbox command center, engineered with **PyQt6** and **qasync**, connecting to the **Google Gemini Multimodal Live API** (`gemini-2.5-flash-native-audio-latest`). This system delivers ultra-low latency, bidirectional audio streaming designed for real-time conversation and inbound B2B qualification sandboxes.

Developed under the engineering guidelines of **ABT PLUS LLC (Automated Business Technologies)**.

---

## 🚀 Core Features

- **Native Desktop Client**: Completely eliminates the browser-server stack overhead, driving direct audio sockets from local hardware to Gemini Live servers.
- **Unified QEventLoop**: Leverages `qasync` to orchestrate both asynchronous WebSocket stream transfers and native Qt GUI updates in a single thread-safe event loop.
- **Thread-Isolated Audio Hardware**: Synergizes PyAudio input/output by running blocking hardware interactions in `asyncio.to_thread` pools, keeping the main loop responsive to Websocket heartbeats (solving keepalive timeout drops).
- **Acoustic Echo Suppression (AEC)**: Features an automatic software echo-suppression switch that mutes/dampens microphone capture while the agent speaker is active, preventing self-interruption feedback loops on standard desktop speakers.
- **Instant Turn Interruption**: Uses PyAudio hardware stream flushes (`stop_stream` / `start_stream`) to instantly discard queued audio frames when the user speaks over the agent, providing a natural full-duplex conversational flow.
- **Customizable Persona Editor**: Real-time persona/prompt override configuration pane.

---

## 📊 Architectural Workflow & System Topology

```
                      ┌──────────────────────────────────────┐
                      │    PyQt6 Desktop Control Console      │
                      │  (Dark Mode QSS, Status Indicator)   │
                      └──────────────────┬───────────────────┘
                                         │
                                         ▼
                      ┌──────────────────────────────────────┐
                      │    qasync Unified Thread Loop        │
                      └────┬────────────────────────────▲────┘
                           │                            │
             (16kHz Audio) │                            │ (24kHz Audio)
                           ▼                            │
      ┌───────────────────────────┐        ┌────────────┴──────────────┐
      │  Hardware Microphone Array │        │  Hardware Speaker Output  │
      │   (asyncio.to_thread mic) │        │ (asyncio.to_thread spk)   │
      └────────────┬──────────────┘        └────────────▲──────────────┘
                   │                                    │
                   ▼ (16kHz PCM chunks)                 │ (24kHz PCM chunks)
      ┌───────────────────────────┐        ┌────────────┴──────────────┐
      │  WebSocket Uplink Stream  ├───────►│  WebSocket Downlink Stream│
      │ (session.send_realtime)   │        │     (session.receive)     │
      └───────────────────────────┘        └───────────────────────────┘
```

---

## ⚙️ Installation & Sandbox Setup

### 1. Prerequisites
Ensure you have the following system libraries installed on your Linux Mint/Ubuntu system:
```bash
sudo apt-get update
sudo apt-get install portaudio19-dev python3-pyaudio python3-pip python3-venv
```

### 2. Clone & Environment Configuration
Clone the repository to your local projects sandbox, then set up the virtual environment:
```bash
git clone https://github.com/salmannasir2025/call-agent-gemini-live.git
cd call-agent-gemini-live

# Initialize virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. API Key Setup
Create a `.env` file in the root directory:
```env
GEMINI_API_KEY="your_google_gemini_api_key_here"
```

---

## ▶️ How to Launch

### Launching the Desktop UI
You can start the graphical workspace by running:
```bash
./run_agent_ui.sh
```
*Note: This script verifies if another instance is already running and logs console outputs to `agent_ui.log`.*

### Launching the CLI Sandbox
For headless terminal evaluation, you can launch:
```bash
python3 gemini_agent.py
```

---

## 📧 Corporate Contact & Enterprise Support
For custom B2B automation solutions, CRM system integrations (SMS, email nurture tracks, AI scheduler), or custom telecom flows:
* **Website**: [www.abtplusllc.com](http://www.abtplusllc.com)
* **Support Email**: [support@abtplusllc.com](mailto:support@abtplusllc.com)

---

## ⚖️ Open-Source Academic Licensing & Disclaimer
This repository is open-sourced under the terms of the standard **MIT License**. It represents a high-performance architectural Proof of Concept (PoC) engineered strictly for technical study, local environment evaluation, and real-time streaming middleware orchestration sandbox testing.
* **Operational & Corporate Immunity**: This software is provided "as is", without warranty of any kind. ABT PLUS LLC (Automated Business Technologies) assumes zero liability, tracking obligations, or financial tracing responsibility for API token expenditures, telephony configuration connections, or network resource utilization linked to this open-source framework.
* **Compliance Boundary**: Users bear sole individual responsibility for ensuring that automated bidirectional audio channels, microphone streaming loops, and voice-processing logic conform to regional telecom frameworks, regional privacy regulations, and target platform terms of service.
