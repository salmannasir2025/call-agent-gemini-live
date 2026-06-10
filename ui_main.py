#!/usr/bin/env python3
import sys
import os
import asyncio
import pyaudio
from dotenv import load_dotenv
from google import genai
from google.genai import types
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QPushButton, QTextEdit, QLabel, QFrame,
    QSizePolicy, QCheckBox
)
from PyQt6.QtGui import QPixmap, QFont, QIcon, QColor
from PyQt6.QtCore import Qt, pyqtSlot
from qasync import QEventLoop, asyncSlot

# Load environment securely
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

class GeminiLiveAgentUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ABT PLUS | Voice AI Command Center")
        self.setMinimumSize(850, 600)
        self.resize(950, 680)

        # Style System: Elite Dark Glassmorphism QSS
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0b0c10;
            }
            QWidget#central {
                background-color: #0b0c10;
            }
            QFrame.panel {
                background-color: #121620;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 16px;
            }
            QLabel {
                color: #f3f4f6;
                font-family: 'Plus Jakarta Sans', 'Segoe UI', Arial;
            }
            QLabel#brandText {
                font-size: 22px;
                font-weight: bold;
                color: #ffffff;
            }
            QLabel#badge {
                font-size: 11px;
                font-weight: bold;
                color: #00ffd2;
                background-color: rgba(0, 255, 210, 0.08);
                border: 1px solid rgba(0, 255, 210, 0.25);
                border-radius: 10px;
                padding: 4px 10px;
            }
            QLabel#statusText {
                font-size: 13px;
                font-weight: 600;
                color: #9ca3af;
            }
            QPushButton {
                font-family: 'Outfit', 'Segoe UI', Arial;
                font-weight: 600;
                border-radius: 10px;
                padding: 10px 18px;
                font-size: 13px;
            }
            QPushButton#powerBtn {
                background-color: #1f2937;
                color: #f3f4f6;
                border: 2px solid rgba(255, 255, 255, 0.1);
                font-size: 15px;
                font-weight: bold;
                padding: 14px 28px;
            }
            QPushButton#powerBtn:hover {
                background-color: #374151;
                border-color: rgba(0, 255, 210, 0.5);
            }
            QPushButton#powerBtn.active {
                background-color: #00ffd2;
                color: #0b0c10;
                border-color: #ffffff;
            }
            QPushButton#powerBtn.active:hover {
                background-color: #00cca8;
            }
            QPushButton#applyBtn {
                background-color: #9333ea;
                color: #ffffff;
                border: none;
                box-shadow: 0 4px 10px rgba(147, 51, 234, 0.3);
            }
            QPushButton#applyBtn:hover {
                background-color: #a855f7;
            }
            QTextEdit {
                background-color: #05070a;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 12px;
                color: #94a3b8;
                padding: 12px;
                font-size: 13px;
            }
            QTextEdit#terminal {
                font-family: 'JetBrains Mono', 'Courier New', monospace;
                font-size: 12px;
            }
            QTextEdit#promptEdit {
                font-family: 'Plus Jakarta Sans', 'Segoe UI', Arial;
                color: #f3f4f6;
                background-color: rgba(0, 0, 0, 0.25);
            }
            QTextEdit#promptEdit:focus {
                border: 1px solid #00ffd2;
            }
        """)

        # Core State Variables
        self.is_running = False
        self.pipeline_task = None
        self.stop_event = None
        self.p_audio = None
        self.speaker_playing = False
        
        self.system_instruction = (
            "You are a professional AI voice assistant representing ABT PLUS LLC, "
            "a B2B automation company that builds AI-powered systems for service businesses. "
            "ABT PLUS specializes in automated lead capture, AI qualification, SMS and email nurture sequences, "
            "and calendar booking integrations. Your job is to engage inbound prospects, understand their business needs, "
            "qualify them by asking about their current lead flow and pain points, and book strategy calls. "
            "Be conversational, confident, concise, and solutions-oriented. Never be pushy. "
            "Speak like a knowledgeable systems engineer who genuinely wants to help businesses "
            "stop losing leads to slow follow-up."
        )
        self.model_id = "gemini-2.5-flash-native-audio-latest"

        self.setup_ui()

    def setup_ui(self):
        # Central widget
        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)

        # --- HEADER ROW ---
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)

        # Brand Logo / Text
        import os
        logo_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "website/logos/logo1.png")
        self.logo_label = QLabel()
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            self.logo_label.setPixmap(pixmap.scaled(180, 50, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else:
            self.logo_label.setText("ABT PLUS")
            self.logo_label.setObjectName("brandText")
        
        header_layout.addWidget(self.logo_label)
        header_layout.addStretch()

        # Engine Badge
        badge = QLabel("Gemini Live Core")
        badge.setObjectName("badge")
        header_layout.addWidget(badge)
        main_layout.addWidget(header_widget)

        # --- BODY DIVISION ---
        body_widget = QWidget()
        body_layout = QHBoxLayout(body_widget)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(24)

        # LEFT COLUMN (Controls & Settings)
        left_col = QWidget()
        left_layout = QVBoxLayout(left_col)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(20)

        # Voice Activation Panel
        act_panel = QFrame()
        act_panel.setObjectName("actPanel")
        act_panel.setProperty("class", "panel")
        act_layout = QVBoxLayout(act_panel)
        act_layout.setContentsMargins(24, 24, 24, 24)
        act_layout.setSpacing(20)

        act_title = QLabel("🎙️ Voice Pipeline Control")
        act_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #ffffff;")
        act_layout.addWidget(act_title)

        # Status Visuals
        status_row = QHBoxLayout()
        self.indicator = QLabel("●")
        self.indicator.setStyleSheet("color: #6b7280; font-size: 18px;")
        self.status_lbl = QLabel("OFFLINE")
        self.status_lbl.setObjectName("statusText")
        status_row.addWidget(self.indicator)
        status_row.addWidget(self.status_lbl)
        status_row.addStretch()
        act_layout.addLayout(status_row)

        # Core Power Trigger Button
        self.power_btn = QPushButton("▶ Activate Live Agent")
        self.power_btn.setObjectName("powerBtn")
        self.power_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.power_btn.clicked.connect(self.toggle_agent_state)
        act_layout.addWidget(self.power_btn)

        # Acoustic Echo Suppression toggle
        self.echo_suppress_cb = QCheckBox("Acoustic Echo Suppression (Auto-Mute Mic)")
        self.echo_suppress_cb.setObjectName("echoSuppressCb")
        self.echo_suppress_cb.setCursor(Qt.CursorShape.PointingHandCursor)
        self.echo_suppress_cb.setStyleSheet("color: #94a3b8; font-size: 12px; margin-top: 4px;")
        self.echo_suppress_cb.setChecked(True)
        act_layout.addWidget(self.echo_suppress_cb)

        left_layout.addWidget(act_panel)

        # Configuration Panel
        config_panel = QFrame()
        config_panel.setProperty("class", "panel")
        config_layout = QVBoxLayout(config_panel)
        config_layout.setContentsMargins(24, 24, 24, 24)
        config_layout.setSpacing(14)

        config_title = QLabel("⚙️ AI Agent Persona Configuration")
        config_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #ffffff;")
        config_layout.addWidget(config_title)

        self.prompt_edit = QTextEdit()
        self.prompt_edit.setObjectName("promptEdit")
        self.prompt_edit.setPlainText(self.system_instruction)
        config_layout.addWidget(self.prompt_edit)

        self.apply_btn = QPushButton("Apply Configuration")
        self.apply_btn.setObjectName("applyBtn")
        self.apply_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.apply_btn.clicked.connect(self.apply_prompt_config)
        config_layout.addWidget(self.apply_btn)

        left_layout.addWidget(config_panel)
        body_layout.addWidget(left_col, 4)

        # RIGHT COLUMN (Logs Terminal)
        right_panel = QFrame()
        right_panel.setProperty("class", "panel")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(24, 24, 24, 24)
        right_layout.setSpacing(14)

        right_header = QHBoxLayout()
        console_title = QLabel("📊 Real-time Operations Logs")
        console_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #ffffff;")
        right_header.addWidget(console_title)
        right_header.addStretch()

        clear_btn = QPushButton("Clear")
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #9ca3af;
                font-size: 11px;
                padding: 4px 10px;
                border: 1px solid rgba(255,255,255,0.1);
            }
            QPushButton:hover {
                color: #ffffff;
                border-color: rgba(255,255,255,0.25);
            }
        """)
        clear_btn.clicked.connect(self.clear_logs)
        right_header.addWidget(clear_btn)
        right_layout.addLayout(right_header)

        self.terminal = QTextEdit()
        self.terminal.setObjectName("terminal")
        self.terminal.setReadOnly(True)
        right_layout.addWidget(self.terminal)

        body_layout.addWidget(right_panel, 6)
        main_layout.addWidget(body_widget)

        # Footer Row
        footer = QLabel("© 2026 ABT PLUS LLC. All Rights Reserved. Private & Confidential.")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("color: #4b5563; font-size: 11px; margin-top: 10px;")
        main_layout.addWidget(footer)

        self.log_entry("System application initialized. Ready.", "#00ffd2")

    def log_entry(self, message: str, color_hex: str = "#94a3b8"):
        t_val = asyncio.get_event_loop().time()
        formatted = f'<span style="color: #475569;">[{t_val:.2f}]</span> <span style="color: {color_hex};">{message}</span>'
        self.terminal.append(formatted)
        
        # Scroll to bottom
        scrollbar = self.terminal.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        
        # Mirror to standard stdout for file logging
        print(f"[{t_val:.2f}] {message}", flush=True)

    def clear_logs(self):
        self.terminal.clear()
        self.log_entry("Console cleared.", "#00ffd2")

    @pyqtSlot()
    def apply_prompt_config(self):
        self.system_instruction = self.prompt_edit.toPlainText().strip()
        self.log_entry("📋 System instruction configuration updated.", "#a855f7")
        if self.is_running:
            self.log_entry("🔄 Action Alert: Please restart the Live Agent to apply the new Persona Configuration.", "#f59e0b")

    @asyncSlot()
    async def toggle_agent_state(self):
        if self.is_running:
            await self.stop_agent()
        else:
            await self.start_agent()

    async def start_agent(self):
        if not GEMINI_API_KEY:
            self.log_entry("❌ CRITICAL: GEMINI_API_KEY missing from .env config.", "#ef4444")
            return

        self.is_running = True
        self.power_btn.setText("■ Stop Live Agent")
        self.power_btn.setProperty("class", "active")
        # Force stylesheet update
        self.power_btn.style().unpolish(self.power_btn)
        self.power_btn.style().polish(self.power_btn)
        
        self.indicator.setStyleSheet("color: #f59e0b; font-size: 18px;")
        self.status_lbl.setText("HANDSHAKING...")
        
        self.stop_event = asyncio.Event()
        
        # Spawn the voice pipeline task
        self.pipeline_task = asyncio.create_task(self.run_voice_pipeline())
        self.log_entry("⏳ Spawning audio WebSocket stream pipeline...", "#00ffd2")

    async def stop_agent(self):
        if not self.is_running:
            return

        self.log_entry("⏳ Sending halt command to voice streams...", "#ef4444")
        if self.stop_event:
            self.stop_event.set()
        
        if self.pipeline_task:
            try:
                await self.pipeline_task
            except asyncio.CancelledError:
                pass
            self.pipeline_task = None

        self.is_running = False
        self.power_btn.setText("▶ Activate Live Agent")
        self.power_btn.setProperty("class", "")
        self.power_btn.style().unpolish(self.power_btn)
        self.power_btn.style().polish(self.power_btn)
        
        self.indicator.setStyleSheet("color: #6b7280; font-size: 18px;")
        self.status_lbl.setText("OFFLINE")
        self.log_entry("🛑 Voice Agent safely stopped.", "#ef4444")

    async def run_voice_pipeline(self):
        FORMAT = pyaudio.paInt16
        CHANNELS = 1
        MIC_RATE = 16000   # Gemini Live input: 16kHz
        SPK_RATE = 24000   # Gemini 2.5 native audio output: 24kHz
        CHUNK = 512

        self.p_audio = pyaudio.PyAudio()
        client = genai.Client(api_key=GEMINI_API_KEY)

        config = types.LiveConnectConfig(
            response_modalities=[types.Modality.AUDIO],
            system_instruction=types.Content(
                parts=[types.Part(text=self.system_instruction)]
            )
        )

        reconnect_delay = 2
        attempt = 0

        while not self.stop_event.is_set():
            attempt += 1
            if attempt > 1:
                self.log_entry(f"🔄 Reconnecting (attempt {attempt})...", "#f59e0b")
                self.indicator.setStyleSheet("color: #f59e0b; font-size: 18px;")
                self.status_lbl.setText("RECONNECTING...")
                await asyncio.sleep(reconnect_delay)
                if self.stop_event.is_set():
                    break

            try:
                self.log_entry(f"📡 Handshaking with Gemini Live Endpoint ({self.model_id})...", "#00ffd2")
                async with client.aio.live.connect(model=self.model_id, config=config) as session:
                    self.indicator.setStyleSheet("color: #00ffd2; font-size: 18px;")
                    self.status_lbl.setText("ONLINE & LISTENING")
                    self.log_entry("🟢 Live Connection Established. Voice Pipeline Active.", "#10b981")
                    reconnect_delay = 2  # reset on successful connect

                    # Open audio hardware
                    mic_stream = self.p_audio.open(
                        format=FORMAT, channels=CHANNELS, rate=MIC_RATE,
                        input=True, frames_per_buffer=CHUNK
                    )
                    speaker_stream = self.p_audio.open(
                        format=FORMAT, channels=CHANNELS, rate=SPK_RATE,
                        output=True, frames_per_buffer=CHUNK
                    )
                    self.log_entry("🎙️ Microphone (16kHz) + 🔊 Speaker (24kHz) active.", "#10b981")

                    async def audio_input_streamer():
                        try:
                            while not self.stop_event.is_set():
                                # asyncio.to_thread keeps the event loop free for WebSocket ping/pong
                                data = await asyncio.to_thread(mic_stream.read, CHUNK, False)
                                if self.echo_suppress_cb.isChecked() and self.speaker_playing:
                                    data = b"\x00" * len(data)
                                await session.send_realtime_input(
                                    audio=types.Blob(data=data, mime_type=f"audio/pcm;rate={MIC_RATE}")
                                )
                        except asyncio.CancelledError:
                            pass
                        except Exception as e:
                            if not self.stop_event.is_set():
                                raise
                        finally:
                            mic_stream.stop_stream()
                            mic_stream.close()

                    async def audio_output_player():
                        try:
                            while not self.stop_event.is_set():
                                async for response in session.receive():
                                    if self.stop_event.is_set():
                                        break
                                    server_content = response.server_content
                                    if server_content is not None:
                                        if server_content.interrupted:
                                            self.log_entry("⚡ Interruption: flushing audio buffer.", "#f59e0b")
                                            await asyncio.to_thread(speaker_stream.stop_stream)
                                            await asyncio.to_thread(speaker_stream.start_stream)
                                        elif server_content.model_turn is not None:
                                            for part in server_content.model_turn.parts:
                                                if part.inline_data is not None and "audio" in part.inline_data.mime_type:
                                                    self.speaker_playing = True
                                                    await asyncio.to_thread(speaker_stream.write, part.inline_data.data)
                                                    self.speaker_playing = False
                                # A short pause to prevent tight looping if the connection has issues
                                await asyncio.sleep(0.1)
                        except asyncio.CancelledError:
                            pass
                        except Exception as e:
                            if not self.stop_event.is_set():
                                raise
                        finally:
                            speaker_stream.stop_stream()
                            speaker_stream.close()

                    input_task = asyncio.create_task(audio_input_streamer())
                    output_task = asyncio.create_task(audio_output_player())

                    done, pending = await asyncio.wait(
                        [input_task, output_task, asyncio.create_task(self.stop_event.wait())],
                        return_when=asyncio.FIRST_COMPLETED
                    )
                    for t in pending:
                        t.cancel()
                    await asyncio.gather(*pending, return_exceptions=True)

                    # Check if we exited cleanly or due to an error
                    for t in done:
                        name = "StopEvent"
                        if t == input_task:
                            name = "InputTask"
                        elif t == output_task:
                            name = "OutputTask"
                        
                        if t.cancelled():
                            self.log_entry(f"ℹ️ {name} was cancelled.", "#6b7280")
                        else:
                            exc = t.exception()
                            if exc:
                                self.log_entry(f"❌ {name} failed: {exc}", "#ef4444")
                            else:
                                self.log_entry(f"ℹ️ {name} completed cleanly.", "#3b82f6")

            except Exception as e:
                if self.stop_event.is_set():
                    break
                self.log_entry(f"❌ Connection lost: {e}", "#ef4444")
                reconnect_delay = min(reconnect_delay * 2, 30)  # exponential backoff capped at 30s

        # Final cleanup
        if self.p_audio:
            self.p_audio.terminate()
            self.p_audio = None

        if self.is_running:
            self.power_btn.setText("▶ Activate Live Agent")
            self.power_btn.setProperty("class", "")
            self.power_btn.style().unpolish(self.power_btn)
            self.power_btn.style().polish(self.power_btn)
            self.indicator.setStyleSheet("color: #6b7280; font-size: 18px;")
            self.status_lbl.setText("OFFLINE")
            self.is_running = False

    def closeEvent(self, event):
        # Stop everything cleanly on window close
        if self.is_running:
            loop = asyncio.get_event_loop()
            loop.create_task(self.stop_agent())
        event.accept()

def main():
    app = QApplication(sys.argv)
    loop = QEventLoop(app)
    asyncio.set_event_loop(loop)

    def handle_exception(loop, context):
        msg = context.get("exception", context["message"])
        print(f"⚠️ Unhandled loop exception: {msg}", flush=True)
        if "exception" in context:
            import traceback
            exc = context["exception"]
            traceback.print_exception(type(exc), exc, exc.__traceback__)
    loop.set_exception_handler(handle_exception)

    window = GeminiLiveAgentUI()
    window.show()

    with loop:
        loop.run_forever()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n🛑 UI Application safely closed.")
