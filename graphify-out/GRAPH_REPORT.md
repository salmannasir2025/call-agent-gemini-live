# Graph Report - call-agent-gemini-live  (2026-06-10)

## Corpus Check
- 5 files · ~2,791 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 40 nodes · 53 edges · 8 communities (6 shown, 2 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.8)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `48617ee0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]

## God Nodes (most connected - your core abstractions)
1. `GeminiLiveAgentUI` - 13 edges
2. `🎙️ Call Agent Gemini Live` - 7 edges
3. `audio_input_streamer()` - 4 edges
4. `audio_output_player()` - 4 edges
5. `run_live_agent()` - 4 edges
6. `⚙️ Installation & Sandbox Setup` - 4 edges
7. `▶️ How to Launch` - 3 edges
8. `run_agent_ui.sh script` - 2 edges
9. `is_running()` - 2 edges
10. `test_model()` - 2 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (8 total, 2 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.22
Nodes (8): 📊 Architectural Workflow & System Topology, 🎙️ Call Agent Gemini Live, 🚀 Core Features, 📧 Corporate Contact & Enterprise Support, ▶️ How to Launch, Launching the CLI Sandbox, Launching the Desktop UI, ⚖️ Open-Source Academic Licensing & Disclaimer

### Community 1 - "Community 1"
Cohesion: 0.36
Nodes (6): audio_input_streamer(), audio_output_player(), Captures hardware microphone array and streams raw PCM bytes to Gemini Live., Listens to the active Gemini Live WebSocket and pushes sound buffers to speakers, Initializes the Multimodal Live WebSocket handshake pipeline., run_live_agent()

### Community 2 - "Community 2"
Cohesion: 0.47
Nodes (3): QMainWindow, GeminiLiveAgentUI, main()

### Community 3 - "Community 3"
Cohesion: 0.50
Nodes (4): 1. Prerequisites, 2. Clone & Environment Configuration, 3. API Key Setup, ⚙️ Installation & Sandbox Setup

## Knowledge Gaps
- **9 isolated node(s):** `🚀 Core Features`, `📊 Architectural Workflow & System Topology`, `1. Prerequisites`, `2. Clone & Environment Configuration`, `3. API Key Setup` (+4 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GeminiLiveAgentUI` connect `Community 2` to `Community 1`, `Community 4`, `Community 7`?**
  _High betweenness centrality (0.147) - this node is a cross-community bridge._
- **Why does `🎙️ Call Agent Gemini Live` connect `Community 0` to `Community 3`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **What connects `Captures hardware microphone array and streams raw PCM bytes to Gemini Live.`, `Listens to the active Gemini Live WebSocket and pushes sound buffers to speakers`, `Initializes the Multimodal Live WebSocket handshake pipeline.` to the rest of the system?**
  _12 weakly-connected nodes found - possible documentation gaps or missing edges._