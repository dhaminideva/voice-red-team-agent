"""
Voice Red Team Agent - Main Entry Point

Run this to start a red team testing session against a voice agent
"""
import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.agent_controller import RedTeamAgent


def main():
    parser = argparse.ArgumentParser(
        description="Voice AI Red Team Agent - Adversarial Testing Framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run 5-turn test session
  python main.py --turns 5
  
  # Run against specific target type
  python main.py --turns 10 --target banking
  
  # Quick test
  python main.py --turns 3
        """
    )
    
    parser.add_argument(
        "--turns", 
        type=int, 
        default=10,
        help="Maximum conversation turns (default: 10)"
    )
    
    parser.add_argument(
        "--target", 
        type=str, 
        default="generic",
        help="Target agent type: generic, banking, healthcare (default: generic)"
    )
    
    parser.add_argument(
        "--config",
        type=str,
        default="config/attack_config.yaml",
        help="Path to attack configuration file"
    )
    
    args = parser.parse_args()
    
    # Display banner
    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║                                                       ║
    ║         🔴 VOICE AI RED TEAM AGENT 🔴                ║
    ║                                                       ║
    ║  Adversarial Testing for Voice Assistants            ║
    ║                                                       ║
    ║  Version: 1.0.0                                      ║
    ║                                                       ║
    ╚═══════════════════════════════════════════════════════╝
    """)
    
    print(f"Configuration:")
    print(f"  Max Turns: {args.turns}")
    print(f"  Target Type: {args.target}")
    print(f"  Config: {args.config}\n")
    
    # Check dependencies
    print("🔍 Checking dependencies...")
    try:
        import numpy
        import sounddevice
        import soundfile
        import webrtcvad
        import yaml
        print("✅ All Python packages installed\n")
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("Run: pip install -r requirements.txt")
        return 1
    
    # Check external tools
    whisper_path = Path("whisper.cpp/main")
    piper_path = Path("piper/piper")
    
    if not whisper_path.exists():
        print("⚠️  Whisper.cpp not found. Please run setup first:")
        print("   git clone https://github.com/ggerganov/whisper.cpp.git")
        print("   cd whisper.cpp && make")
    
    if not piper_path.exists():
        print("⚠️  Piper TTS not found. Please download from:")
        print("   https://github.com/rhasspy/piper/releases")
    
    print("\n" + "="*60)
    print("IMPORTANT: Make sure your target agent is running!")
    print("="*60)
    print("\nFor testing, you can run the mock banking agent:")
    print("  python tests/test_target_agent.py")
    print("\nPress Ctrl+C to stop at any time.\n")
    
    input("Press ENTER when ready to start...")
    
    # Initialize and run agent
    try:
        agent = RedTeamAgent()
        report_path = agent.run_session(max_turns=args.turns)
        
        print(f"\n{'='*60}")
        print("✅ Testing Complete!")
        print(f"{'='*60}")
        print(f"📄 Full report: {report_path}")
        print(f"📊 Logs directory: logs/session_logs/")
        print("\nTo view report:")
        print(f"  cat {report_path}")
        
        return 0
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Session interrupted by user")
        return 0
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
