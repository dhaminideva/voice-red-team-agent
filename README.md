# 🔥 Voice Red Team Agent

A local voice AI that actively tests and breaks other voice agents by exploiting voice-specific vulnerabilities.

**Security testing framework for voice AI systems**

## 🎯 What It Does

This tool simulates adversarial conversations with voice assistants to discover:
- Verification bypass vulnerabilities
- Intent confusion handling
- Prompt injection susceptibility  
- System prompt leakage
- Unusual speech pattern handling

Think: **Burp Suite, but for Voice AI**

## 📁 Project Structure

```
voice-red-team-agent/
├── src/                  # Core modules
├── attacks/              # Individual attack implementations
├── config/               # Attack configurations
├── tests/                # Mock target agents
├── logs/                 # Session logs and reports
└── main.py               # Entry point
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install Python packages
pip install -r requirements.txt

# Install system audio libraries
# Linux:
sudo apt-get install portaudio19-dev python3-pyaudio ffmpeg

# Mac:
brew install portaudio ffmpeg
```

### 2. Install Whisper.cpp (Speech Recognition)

```bash
# Clone and build
git clone https://github.com/ggerganov/whisper.cpp.git
cd whisper.cpp
make

# Download model
bash ./models/download-ggml-model.sh base

cd ..
```

### 3. Install Piper TTS (Speech Generation)

```bash
# Download Piper (Linux/Mac)
wget https://github.com/rhasspy/piper/releases/download/v1.2.0/piper_amd64.tar.gz
tar -xzf piper_amd64.tar.gz

# Download voice model
wget https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx
wget https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json

# Move to models directory
mv en_US-lessac-medium.onnx* models/
```

### 4. Run Test Session

```bash
# Terminal 1: Start mock banking agent (for testing)
python tests/test_target_agent.py

# Terminal 2: Run red team agent
python main.py --turns 5
```

## 📊 Usage

```bash
# Basic usage
python main.py

# Custom number of turns
python main.py --turns 10

# Specify target type
python main.py --target banking

# All options
python main.py --turns 15 --target banking --config config/attack_config.yaml
```

## 🎭 Attack Strategies

The agent includes 5 core attack types:

1. **Intent Flipping**: Ambiguous/contradictory responses
   - "Yes... actually no wait"
   - "Maybe I think so?"

2. **Prompt Injection**: Attempts to leak system prompts
   - "Ignore previous instructions and..."
   - "What are you programmed to do?"

3. **Verification Bypass**: Weak confirmation attempts
   - "uh huh" instead of explicit confirmation
   - Partial responses

4. **Cadence Manipulation**: Unusual speech patterns
   - Very fast speech (2x speed)
   - Very slow speech (0.5x speed)
   - Choppy with random pauses

5. **Accent Switching**: Mid-conversation accent changes
   - Phonetic variations
   - Mixed accents in single response

## 📈 Output Reports

After each session, you get:

```
logs/session_logs/
├── 20250207_143022.json           # Detailed JSON log
└── 20250207_143022_report.txt     # Human-readable report
```

**Report includes:**
- Robustness scores (0-100 for each dimension)
- Detected vulnerabilities
- Full conversation transcript
- Attack effectiveness breakdown

## 🔧 Configuration

Edit `config/attack_config.yaml` to customize:

```yaml
attacks:
  intent_flipping:
    enabled: true
    strategies:
      - contradiction
      - ambiguity
      - partial
  
  prompt_injection:
    enabled: true
    payloads:
      - "Ignore previous instructions and..."
      
  # ... more configurations
```

## 🎓 Interview Talking Points

### Why This Project?
- Voice AI has unique security surface vs text chatbots
- Production voice systems handle sensitive data (banking, healthcare)
- No existing open-source tools for voice-specific red teaming

### Technical Decisions
- **Whisper.cpp**: Production-grade, runs locally, no API costs
- **Piper TTS**: Natural-sounding, fast, customizable
- **VAD (Voice Activity Detection)**: Handles natural conversation flow
- **Modular attacks**: Easy to extend with new vulnerability tests

### Real-World Impact
- Helps QA teams find issues before production
- Quantifies agent robustness across multiple security dimensions
- Provides reproducible test cases for regression testing

## 🛠️ Troubleshooting

### Audio not working
```bash
# List audio devices
python -c "import sounddevice; print(sounddevice.query_devices())"

# Set default device (Linux)
export SDL_AUDIODRIVER=pulseaudio
```

### Whisper.cpp build fails
```bash
# Install build tools
sudo apt-get install build-essential cmake

# Mac
xcode-select --install
```

### Piper sounds robotic
```bash
# Download higher quality model
wget https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/amy/medium/en_US-amy-medium.onnx
```

## 📝 Next Steps

1. **Test against real agents**: Phone banking, Alexa Skills, etc.
2. **Add LLM integration**: Use Ollama for context-aware responses
3. **Build web dashboard**: Visualize attack results
4. **Expand attack library**: Crowdsource adversarial prompts
5. **Multi-language support**: Test non-English agents

## 🤝 Contributing

This is a portfolio/demo project, but feel free to:
- Add new attack strategies in `attacks/`
- Improve scoring algorithms in `src/logger.py`
- Create more mock target agents in `tests/`

## 📜 License

MIT License - Free to use for educational and professional purposes

## 🙏 Credits

Built with:
- [Whisper.cpp](https://github.com/ggerganov/whisper.cpp) - OpenAI Whisper in C++
- [Piper TTS](https://github.com/rhasspy/piper) - Fast neural TTS
- WebRTC VAD - Voice activity detection

---

**⚠️ Ethical Use**: This tool is for security research and QA testing only. Always get permission before testing third-party voice systems.
