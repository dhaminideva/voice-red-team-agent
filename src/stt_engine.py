"""
Speech-to-Text using Whisper.cpp
Transcribes audio to text with timestamps
"""
import subprocess
import json
import os
import re
from pathlib import Path


class WhisperSTT:
    def __init__(self, 
                 whisper_path="C:/Users/dhami/Downloads/voice-red-team-agent/voice-red-team-agent/whisper.cpp/build/bin/Release/whisper-cli.exe",
                 model_name="base",
                 language="en"):
        """
        Initialize Whisper STT
        
        Args:
            whisper_path: Path to whisper.cpp directory
            model_name: Model size (tiny, base, small, medium, large)
            language: Language code (en, es, fr, etc.)
        """
        self.whisper_path = Path("C:/Users/dhami/Downloads/voice-red-team-agent/voice-red-team-agent/whisper.cpp/build/bin/Release/whisper-cli.exe")
        self.model_path = Path("C:/Users/dhami/Downloads/voice-red-team-agent/voice-red-team-agent/whisper.cpp/models/ggml-base.bin")
        self.main_binary = Path("C:/Users/dhami/Downloads/voice-red-team-agent/voice-red-team-agent/whisper.cpp/build/bin/Release/whisper-cli.exe")
        self.language = language
        
        # Verify paths
        if not self.model_path.exists():
            print(f"⚠️  Model not found: {self.model_path}")
            print("Download from whisper.cpp/models/")
        if not self.main_binary.exists():
            print(f"⚠️  Whisper binary not found: {self.main_binary}")
            print("Build whisper.cpp first")
    
    def transcribe(self, audio_file, output_format="txt"):
        """
        Transcribe audio file to text
        
        Args:
            audio_file: Path to WAV file (16kHz, mono)
            output_format: Output format (txt, json, srt, vtt)
            
        Returns:
            dict with 'text', 'segments', and 'metadata'
        """
        # Try JSON output first
        cmd_json = [
            str(self.main_binary),
            "-m", str(self.model_path),
            "-f", str(audio_file),
            "-l", self.language,
            "-oj",  # JSON output
            "-t", "4",  # 4 threads
        ]
        
        # Fallback to plain text
        cmd_txt = [
            str(self.main_binary),
            "-m", str(self.model_path),
            "-f", str(audio_file),
            "-l", self.language,
            "-t", "4",
        ]
        
        try:
            # Try JSON first
            result = subprocess.run(
                cmd_json,
                capture_output=True,
                text=True,
                check=False  # Don't throw on non-zero exit
            )
            
            # Try to parse as JSON
            try:
                json_output = json.loads(result.stdout)
                return self._parse_json_output(json_output)
            except (json.JSONDecodeError, ValueError):
                # JSON failed, try plain text mode
                print("⚠️  JSON mode failed, using plain text...")
                result = subprocess.run(
                    cmd_txt,
                    capture_output=True,
                    text=True,
                    check=False
                )
                return self._parse_text_output(result.stdout, result.stderr)
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Whisper error: {e.stderr}")
            return None
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return None
    
    def _parse_json_output(self, json_output):
        """Parse JSON format output from Whisper"""
        try:
            # Extract full text
            if 'transcription' in json_output:
                text = json_output.get('transcription', [{}])[0].get('text', '').strip()
            else:
                text = json_output.get('text', '').strip()
            
            # Extract segments with timestamps
            segments = []
            if 'transcription' in json_output:
                for segment in json_output.get('transcription', []):
                    segments.append({
                        'start': segment.get('timestamps', {}).get('from', 0),
                        'end': segment.get('timestamps', {}).get('to', 0),
                        'text': segment.get('text', '').strip()
                    })
            
            return {
                'text': text,
                'segments': segments,
                'language': json_output.get('language', 'unknown'),
                'duration': segments[-1]['end'] if segments else 0
            }
        except Exception as e:
            print(f"❌ JSON parsing error: {e}")
            return None
    
    def _parse_text_output(self, stdout, stderr):
        """
        Parse plain text output from Whisper
        Handles the standard whisper-cli text format
        """
        # Whisper outputs to stderr usually, but transcript to stdout
        full_output = stdout + "\n" + stderr
        
        # Extract lines that look like transcriptions
        # Format: [00:00:00.000 --> 00:00:02.000]  text here
        lines = full_output.split('\n')
        
        segments = []
        full_text = []
        
        for line in lines:
            line = line.strip()
            
            # Skip empty lines and processing messages
            if not line or line.startswith('[') or 'whisper' in line.lower():
                continue
            
            # Check if line has timestamp format
            timestamp_match = re.match(r'\[(\d{2}:\d{2}:\d{2}\.\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}\.\d{3})\]\s*(.*)', line)
            
            if timestamp_match:
                start_time = timestamp_match.group(1)
                end_time = timestamp_match.group(2)
                text = timestamp_match.group(3).strip()
                
                if text:
                    segments.append({
                        'start': self._time_to_seconds(start_time),
                        'end': self._time_to_seconds(end_time),
                        'text': text
                    })
                    full_text.append(text)
            else:
                # Plain text without timestamps
                if len(line) > 3 and not any(skip in line for skip in ['model', 'processing', 'system']):
                    full_text.append(line)
        
        # Join all text
        transcript = ' '.join(full_text).strip()
        
        # If we didn't find anything, return the raw stdout (last resort)
        if not transcript:
            # Clean up the output
            transcript = stdout.strip()
            # Remove common whisper logging
            transcript = re.sub(r'\[.*?\]', '', transcript)
            transcript = ' '.join(transcript.split())
        
        return {
            'text': transcript,
            'segments': segments,
            'language': 'en',  # Default
            'duration': segments[-1]['end'] if segments else 0
        }
    
    def _time_to_seconds(self, time_str):
        """Convert HH:MM:SS.mmm to seconds"""
        try:
            parts = time_str.split(':')
            hours = int(parts[0])
            minutes = int(parts[1])
            seconds = float(parts[2])
            return hours * 3600 + minutes * 60 + seconds
        except:
            return 0.0
    
    def transcribe_live(self, audio_array, temp_file="temp_audio.wav"):
        """
        Transcribe numpy audio array
        
        Args:
            audio_array: Numpy array of audio samples
            temp_file: Temporary WAV file path
            
        Returns:
            Transcription dict
        """
        from src.audio_capture import AudioCapture
        
        # Save to temp file
        capture = AudioCapture()
        capture.save_wav(audio_array, temp_file)
        
        # Transcribe
        result = self.transcribe(temp_file)
        
        # Cleanup
        try:
            os.remove(temp_file)
        except:
            pass
        
        return result