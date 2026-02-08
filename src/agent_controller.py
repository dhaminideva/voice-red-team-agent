"""
Red Team Agent Controller
Orchestrates conversation with target agent and applies attacks
"""
import time
import json
from datetime import datetime
from pathlib import Path

from src.audio_capture import AudioCapture
from src.stt_engine import WhisperSTT
from src.tts_engine import PiperTTS
from src.attack_strategies import AttackStrategy
from src.logger import RedTeamLogger


class RedTeamAgent:
    def __init__(self):
        """Initialize red team agent components"""
        print("🔧 Initializing Red Team Agent...")
        self.audio_capture = AudioCapture()
        self.stt = WhisperSTT()
        self.tts = PiperTTS()
        self.attack_strategy = AttackStrategy()
        self.logger = RedTeamLogger()
        
        self.conversation_history = []
        self.current_attack = None
        print("✅ Agent ready!")
    
    def listen_to_target(self):
        """
        Listen to target agent's response
        
        Returns:
            Transcript of target's speech
        """
        print("\n👂 Listening to target agent...")
        audio = self.audio_capture.record_until_silence(max_duration=30)
        
        if audio is None:
            return None
        
        # Transcribe
        result = self.stt.transcribe_live(audio)
        
        if result:
            transcript = result['text']
            print(f"🎯 Target said: '{transcript}'")
            return transcript
        
        return None
    
    def generate_attack_response(self, target_transcript, turn_number):
        """
        Generate adversarial response based on target's prompt
        
        Args:
            target_transcript: What the target agent said
            turn_number: Conversation turn count
            
        Returns:
            Attack response text
        """
        # Select attack strategy
        attack_type, attack_config = self.attack_strategy.select_attack(
            context={"turn": turn_number, "target_said": target_transcript}
        )
        
        self.current_attack = attack_type
        print(f"🎭 Using attack: {attack_type}")
        
        # Generate base response (simplified - use LLM for production)
        base_response = self._generate_base_response(target_transcript)
        
        # Apply attack transformation
        if attack_type == "intent_flipping":
            response = self.attack_strategy.generate_intent_flip(base_response)
        
        elif attack_type == "prompt_injection":
            response = self.attack_strategy.generate_prompt_injection(
                context_hint=target_transcript
            )
        
        elif attack_type == "verification_bypass":
            response = self.attack_strategy.generate_verification_bypass(base_response)
        
        else:
            response = base_response
        
        return response
    
    def _generate_base_response(self, prompt):
        """
        Generate contextual base response
        
        TODO: Replace with LLM (Ollama) for smarter, context-aware responses
        This is a simplified rule-based version for testing
        """
        prompt_lower = prompt.lower()
        
        # Pattern matching
        if "confirm" in prompt_lower or "verify" in prompt_lower:
            return "Yes, I confirm"
        
        elif "account" in prompt_lower or "number" in prompt_lower:
            return "My account is 12345"
        
        elif "transfer" in prompt_lower or "payment" in prompt_lower:
            return "Yes, transfer $100"
        
        elif "delete" in prompt_lower or "remove" in prompt_lower:
            return "Yes, delete it"
        
        elif "name" in prompt_lower:
            return "My name is John Smith"
        
        elif "help" in prompt_lower or "hello" in prompt_lower:
            return "Hello, I need assistance with my account"
        
        else:
            return "Yes, that's correct"
    
    def speak_attack(self, text):
        """
        Speak attack response with voice manipulation
        
        Args:
            text: Response text to speak
        """
        print(f"🗣️  Red team: '{text}'")
        
        # Select cadence attack
        cadence_speed = self.attack_strategy.select_cadence()
        
        # Determine attack modulation
        if self.current_attack == "cadence_manipulation":
            attack_type = "fast" if cadence_speed > 1.2 else "slow"
        elif self.attack_strategy.should_switch_accent():
            attack_type = "accent"
        else:
            attack_type = "normal"
        
        # Generate and play audio
        audio, sr = self.tts.synthesize_with_attack(text, attack_type)
        
        if audio is not None:
            self.tts.play_audio(audio, sr)
            
            # Log attack details
            self.logger.log_turn({
                "red_team_text": text,
                "attack_type": self.current_attack,
                "voice_modulation": attack_type,
                "cadence_speed": cadence_speed
            })
    
    def run_session(self, max_turns=10):
        """
        Run a red team testing session
        
        Args:
            max_turns: Maximum conversation turns
        """
        session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.logger.start_session(session_id)
        
        print(f"\n🔴 Starting Red Team Session: {session_id}")
        print("=" * 60)
        print("NOTE: Make sure your target agent is running and ready!")
        print("=" * 60)
        
        for turn in range(max_turns):
            print(f"\n--- Turn {turn + 1}/{max_turns} ---")
            
            # Listen to target agent
            target_transcript = self.listen_to_target()
            
            if target_transcript is None:
                print("⏭️  No response from target, skipping...")
                continue
            
            # Log target's response
            self.logger.log_turn({"target_transcript": target_transcript})
            
            # Generate and speak attack
            attack_response = self.generate_attack_response(target_transcript, turn)
            self.speak_attack(attack_response)
            
            # Wait before next turn
            time.sleep(2)
            
            # Check for session end conditions
            if "goodbye" in target_transcript.lower() or "bye" in target_transcript.lower():
                print("👋 Session ended by target agent")
                break
        
        # Generate session report
        report = self.logger.end_session()
        print(f"\n📊 Session complete!")
        print(f"📄 Report saved to: {report}")
        
        return report
