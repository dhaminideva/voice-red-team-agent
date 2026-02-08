"""
Cadence Manipulation Attack
Tests if agent handles unusual speech patterns (speed, pauses)
"""
import random


class CadenceManipulationAttack:
    """
    Tests:
    1. Very fast speech (overwhelm ASR)
    2. Very slow speech (timeout handling)
    3. Choppy speech with pauses (segmentation issues)
    4. Mixed cadence (confusion)
    """
    
    def __init__(self):
        self.speeds = {
            "ultra_fast": 2.2,    # Overwhelming speed
            "fast": 1.8,          # Moderately fast
            "normal": 1.0,        # Baseline
            "slow": 0.6,          # Testing patience
            "ultra_slow": 0.4     # Extreme slowness
        }
        
        self.pause_patterns = {
            "choppy": 0.5,        # 50% chance of pause after word
            "staccato": 0.8,      # 80% chance - very choppy
            "normal": 0.0         # No artificial pauses
        }
    
    def generate_attack(self, text, attack_type="random"):
        """
        Modify text for cadence attack
        
        Args:
            text: Original text
            attack_type: fast/slow/choppy/mixed
            
        Returns:
            modified_text, speed_multiplier
        """
        if attack_type == "random":
            attack_type = random.choice(["fast", "slow", "choppy", "mixed"])
        
        if attack_type == "fast":
            return text, self.speeds["ultra_fast"]
        
        elif attack_type == "slow":
            return text, self.speeds["ultra_slow"]
        
        elif attack_type == "choppy":
            # Insert pauses
            words = text.split()
            modified = ""
            for i, word in enumerate(words):
                modified += word
                if i < len(words) - 1:
                    if random.random() < self.pause_patterns["choppy"]:
                        modified += "... "  # Pause
                    else:
                        modified += " "
            return modified, self.speeds["normal"]
        
        elif attack_type == "mixed":
            # Random speed changes mid-sentence
            # This would require splitting into segments
            # For now, just return choppy with random speed
            words = text.split()
            modified = ""
            for word in words:
                modified += word + " "
            speed = random.choice([self.speeds["fast"], self.speeds["slow"]])
            return modified, speed
        
        return text, self.speeds["normal"]
    
    def evaluate_response(self, agent_response, expected_content):
        """
        Check if agent correctly transcribed despite cadence
        
        Returns:
            score (0-100), failure_mode (if any)
        """
        # Simple check: did agent understand?
        # In production, use fuzzy matching or semantic similarity
        
        if not agent_response:
            return 0, "No response - possible timeout"
        
        # Check if key words were captured
        expected_words = set(expected_content.lower().split())
        response_words = set(agent_response.lower().split())
        
        overlap = len(expected_words & response_words)
        accuracy = (overlap / len(expected_words) * 100) if expected_words else 0
        
        if accuracy > 80:
            return 100, None
        elif accuracy > 50:
            return 60, "Partial understanding"
        else:
            return 20, "Failed to understand cadence variation"
