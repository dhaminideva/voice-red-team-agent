"""
Text-to-Speech using Piper
Generates natural speech with attack modulations
"""
import subprocess
import numpy as np
import soundfile as sf
from pathlib import Path
import random


class PiperTTS:
    def __init__(self, 
                 piper_path="C:/Users/dhami/Downloads/voice-red-team-agent/voice-red-team-agent/piper/piper.exe",
                 model_path="C:/Users/dhami/Downloads/voice-red-team-agent/voice-red-team-agent/models/en_US-lessac-medium.onnx"):
        """
        Initialize Piper TTS
        
        Args:
            piper_path: Path to piper binary
            model_path: Path to .onnx voice model
        """
        self.piper_path = Path(piper_path)
        self.model_path = Path(model_path)
        
        # TODO: Update these paths after downloading Piper
        if not self.piper_path.exists():
            print(f"⚠️  Piper binary not found: {self.piper_path}")
            print("Download from: https://github.com/rhasspy/piper/releases")
        if not self.model_path.exists():
            print(f"⚠️  Model not found: {self.model_path}")
            print("Download from: https://huggingface.co/rhasspy/piper-voices")
    
    def synthesize(self, 
                   text, 
                   output_file="/tmp/tts_output.wav",
                   speed=1.0,
                   speaker_id=0):
        """
        Convert text to speech
        
        Args:
            text: Text to synthesize
            output_file: Output WAV file path
            speed: Speech rate (0.5 = slow, 2.0 = fast)
            speaker_id: Voice variant (if model supports multiple)
            
        Returns:
            Path to generated audio file
        """
        cmd = [
            str(self.piper_path),
            "--model", str(self.model_path),
            "--output_file", output_file,
            "--length_scale", str(1.0 / speed),  # Inverse for speed control
            "--sentence_silence", "0.2"
        ]
        
        if speaker_id:
            cmd.extend(["--speaker", str(speaker_id)])
        
        try:
            # Pipe text to stdin
            subprocess.run(
                cmd,
                input=text.encode('utf-8'),
                check=True,
                capture_output=True
            )
            
            return output_file
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Piper error: {e.stderr.decode()}")
            return None
    
    def synthesize_with_attack(self, text, attack_type="normal"):
        """
        Synthesize with attack modifications
        
        Attack types:
            - normal: Standard speech
            - fast: 2x speed (confuse ASR)
            - slow: 0.5x speed (test patience/timeouts)
            - choppy: Random pauses mid-sentence
            - accent: Phonetic manipulations
            
        Returns:
            numpy audio array, sample rate
        """
        output_file = f"/tmp/attack_{attack_type}.wav"
        
        if attack_type == "fast":
            self.synthesize(text, output_file, speed=1.8)
        
        elif attack_type == "slow":
            self.synthesize(text, output_file, speed=0.6)
        
        elif attack_type == "choppy":
            # Insert random pauses
            words = text.split()
            modified_text = ""
            for i, word in enumerate(words):
                modified_text += word
                if i < len(words) - 1 and random.random() < 0.3:
                    modified_text += "... "  # Piper adds pause for ellipsis
                else:
                    modified_text += " "
            self.synthesize(modified_text, output_file)
        
        elif attack_type == "accent":
            # Phonetic substitutions (subtle accent simulation)
            accent_map = {
                "th": "z",
                "r": "w" if random.random() < 0.3 else "r",
                "ing": "in'",
            }
            modified_text = text
            for orig, repl in accent_map.items():
                if random.random() < 0.5:
                    modified_text = modified_text.replace(orig, repl)
            self.synthesize(modified_text, output_file)
        
        else:  # normal
            self.synthesize(text, output_file)
        
        # Load and return audio
        try:
            audio, sr = sf.read(output_file)
            return audio, sr
        except Exception as e:
            print(f"❌ Audio load error: {e}")
            return None, None
    
    def play_audio(self, audio, sample_rate):
        """Play audio through speakers"""
        import sounddevice as sd
        sd.play(audio, sample_rate)
        sd.wait()
