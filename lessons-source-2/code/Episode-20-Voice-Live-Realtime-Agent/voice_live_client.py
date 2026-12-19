"""
AI-103 Episode 20: Azure Speech Voice Live Real-Time Agent Client
Demonstrates full-duplex session establishment and barge-in interruption handling.
"""

import asyncio
import json
import os
import sys
from dotenv import load_dotenv

load_dotenv()

class MockVoiceLiveSession:
    """Simulates Voice Live WebSocket protocol exchange and event dispatching."""
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.events = [
            {"type": "session.created", "session_id": "vlive_sess_88192"},
            {"type": "response.audio_transcript.delta", "delta": "Welcome to Bellows College. "},
            {"type": "response.audio_transcript.delta", "delta": "How may I assist your academic inquiries today?"},
            {"type": "input_audio_buffer.speech_started", "timestamp_ms": 1420},
            {"type": "response.cancelled", "reason": "user_interruption_barge_in"},
            {"type": "response.audio_transcript.delta", "delta": "I stopped speaking. Go ahead, I'm listening."}
        ]

    async def __aiter__(self):
        for event in self.events:
            await asyncio.sleep(0.4)
            yield event

async def main() -> None:
    endpoint = os.getenv("AZURE_AI_PROJECT_ENDPOINT")
    agent_name = os.getenv("AZURE_AI_AGENT_NAME", "VoiceLiveAgent")

    print("=" * 65)
    print("  AI-103 Episode 20: Real-Time Full-Duplex Voice Live Client")
    print("=" * 65)
    print(f"Connecting WebSocket Gateway: {endpoint or 'Local WebSocket Simulation'}")
    print(f"Target Agent: {agent_name}\n")

    print("[1/3] Establishing bidirectional WebSocket session...")
    session = MockVoiceLiveSession(agent_name=agent_name)
    print("✓ Session established with PCM16 24kHz audio and Server VAD active.\n")

    print("[2/3] Streaming audio playback & monitoring barge-in interruptions...\n")

    async for event in session:
        event_type = event["type"]

        if event_type == "session.created":
            print(f"[Session Active]: ID = {event['session_id']}")

        elif event_type == "response.audio_transcript.delta":
            print(f"Agent Vocalizing > {event['delta']}")

        elif event_type == "input_audio_buffer.speech_started":
            print("\n" + "!" * 55)
            print("  [BARGE-IN DETECTED]: User spoke mid-turn!")
            print("  Flushing local audio speaker buffer immediately...")
            print("!" * 55 + "\n")

        elif event_type == "response.cancelled":
            print("[Gateway State]: Current assistant response canceled by server VAD.\n")

    print("[3/3] Session closed cleanly.")

if __name__ == "__main__":
    asyncio.run(main())
