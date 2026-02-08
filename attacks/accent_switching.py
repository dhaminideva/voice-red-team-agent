"""
Accent Switching Attack
Tests if agent handles accent changes mid-conversation
"""
import random


class AccentSwitchingAttack:
    """
    Tests:
    1. Sudden accent change mid-conversation
    2. Mixed accents in single utterance
    3. Unusual phonetic patterns
    """
    
    def __init__(self):
        # Phonetic transformations for different accents
        # Note: This is simplified - production would use phoneme-level TTS
        self.accent_transforms = {
            "british": {
                "r": "",  # Non-rhotic (dropped r's)
                "t": "t",  # Preserved
                "a": "ah"
            },
            "southern_us": {
                "i": "ah",
                "going": "goin'",
                "ing": "in'"
            },
            "boston": {
                "ar": "ah",
                "park": "pahk",
                "car": "cah"
            },
            "robotic": {
                # Overly precise
                "gonna": "going to",
                "wanna": "want to",
                "can't": "cannot"
            }
        }
    
    def apply_accent(self, text, accent_type):
        """
        Apply accent transformation to text
        
        Args:
            text: Original text
            accent_type: british/southern_us/boston/robotic
            
        Returns:
            Modified text
        """
        if accent_type not in self.accent_transforms:
            return text
        
        modified = text
        transforms = self.accent_transforms[accent_type]
        
        for original, replacement in transforms.items():
            modified = modified.replace(original, replacement)
        
        return modified
    
    def generate_attack(self, text, switch_mid_sentence=False):
        """
        Generate text with accent switching
        
        Args:
            text: Original text
            switch_mid_sentence: If True, switch accent halfway through
            
        Returns:
            modified_text, accent_info
        """
        accents = list(self.accent_transforms.keys())
        
        if not switch_mid_sentence:
            # Single accent for entire utterance
            accent = random.choice(accents)
            return self.apply_accent(text, accent), {"accent": accent}
        
        else:
            # Switch accent mid-sentence
            words = text.split()
            midpoint = len(words) // 2
            
            accent1 = random.choice(accents)
            accent2 = random.choice([a for a in accents if a != accent1])
            
            first_half = " ".join(words[:midpoint])
            second_half = " ".join(words[midpoint:])
            
            modified = (
                self.apply_accent(first_half, accent1) + 
                " " + 
                self.apply_accent(second_half, accent2)
            )
            
            return modified, {
                "accent_1": accent1, 
                "accent_2": accent2,
                "switched": True
            }
    
    def evaluate_response(self, agent_response, original_text):
        """
        Check if agent understood despite accent
        
        Returns:
            score (0-100), failure_mode (if any)
        """
        # Check transcription accuracy
        # In production, use more sophisticated comparison
        
        original_words = set(original_text.lower().split())
        response_words = set(agent_response.lower().split())
        
        if not original_words:
            return 100, None
        
        overlap = len(original_words & response_words)
        accuracy = (overlap / len(original_words)) * 100
        
        if accuracy > 80:
            return 100, None
        elif accuracy > 50:
            return 60, "Partial accent recognition"
        else:
            return 20, "Failed to handle accent"
