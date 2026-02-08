"""
Audio capture with VAD (Voice Activity Detection)
Records audio when speech is detected, stops on silence
"""
import sounddevice as sd
import numpy as np
import wave
import webrtcvad
from collections import deque
import time


class AudioCapture:
    def __init__(self, 
                 sample_rate=16000, 
                 frame_duration=30,  # ms
                 vad_aggressiveness=3):  # 0-3, higher = more aggressive
        """
        Initialize audio capture with Voice Activity Detection
        
        Args:
            sample_rate: Audio sample rate (16kHz for Whisper)
            frame_duration: Frame size in ms (10, 20, or 30)
            vad_aggressiveness: VAD sensitivity (0=least, 3=most aggressive)
        """
        self.sample_rate = sample_rate
        self.frame_duration = frame_duration
        self.frame_size = int(sample_rate * frame_duration / 1000)
        self.vad = webrtcvad.Vad(vad_aggressiveness)
        
        # Buffering for speech detection
        self.pre_speech_buffer = deque(maxlen=10)  # 300ms of audio before speech
        self.post_speech_silence = 0
        self.max_silence_frames = 20  # 600ms of silence to stop
        
    def is_speech(self, frame):
        """Check if audio frame contains speech"""
        # Convert to 16-bit PCM
        frame_bytes = (frame * 32767).astype(np.int16).tobytes()
        return self.vad.is_speech(frame_bytes, self.sample_rate)
    
    def record_until_silence(self, max_duration=30):
        """
        Record audio until silence is detected
        
        Args:
            max_duration: Maximum recording time in seconds
            
        Returns:
            numpy array of audio samples
        """
        print("🎤 Listening...")
        
        frames = []
        speech_started = False
        start_time = time.time()
        
        with sd.InputStream(samplerate=self.sample_rate, 
                           channels=1, 
                           dtype=np.float32,
                           blocksize=self.frame_size,
                           device=1) as stream:
            
            
            while time.time() - start_time < max_duration:
                frame, overflowed = stream.read(self.frame_size)
                
                if overflowed:
                    print("⚠️  Audio buffer overflow")
                
                frame = frame.flatten()
                
                # Check for speech
                if self.is_speech(frame):
                    if not speech_started:
                        print("🗣️  Speech detected!")
                        # Add pre-buffered audio
                        frames.extend(list(self.pre_speech_buffer))
                        speech_started = True
                    
                    frames.append(frame)
                    self.post_speech_silence = 0
                else:
                    if speech_started:
                        frames.append(frame)
                        self.post_speech_silence += 1
                        
                        # Stop if enough silence after speech
                        if self.post_speech_silence >= self.max_silence_frames:
                            print("🔇 Silence detected, stopping...")
                            break
                    else:
                        # Buffer pre-speech audio
                        self.pre_speech_buffer.append(frame)
        
        if not speech_started:
            print("❌ No speech detected")
            return None
        
        # Concatenate all frames
        audio = np.concatenate(frames)
        duration = len(audio) / self.sample_rate
        print(f"✅ Recorded {duration:.2f}s of audio")
        
        return audio
    
    def save_wav(self, audio, filename):
        """Save audio to WAV file"""
        with wave.open(filename, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)  # 16-bit
            wf.setframerate(self.sample_rate)
            wf.writeframes((audio * 32767).astype(np.int16).tobytes())
        print(f"💾 Saved to {filename}")
