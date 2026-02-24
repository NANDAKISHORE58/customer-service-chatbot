import json
import re
import random
import nltk
from nltk.tokenize import word_tokenize
from spellchecker import SpellChecker
from pathlib import Path

# Download NLTK data (one-time)
nltk.download("punkt_tab", quiet=True)
nltk.download("punkt", quiet=True)

# Initialize spell checker
spell = SpellChecker()

BASE_DIR = Path(__file__).resolve().parent.parent
KB_PATH = BASE_DIR / "data" / "faqs.json"

def load_knowledge_base(path):
    """Load FAQs from JSON."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def preprocess(text):
    """Clean, correct spelling, and tokenize input."""
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", "", text)  # Remove punctuation
    
    # Spelling correction
    words = text.split()
    corrected_words = [spell.correction(word) if spell.unknown([word]) else word for word in words]
    corrected_text = " ".join(corrected_words)
    
    # Tokenize
    tokens = word_tokenize(corrected_text)
    return tokens

def get_response(user_input, kb, fallback_count=0):
    """Get bot response based on input and KB."""
    user_tokens = preprocess(user_input)
    for intent, data in kb.items():
        for pattern in data["patterns"]:
            pattern_lower = pattern.lower()
            if any(word in user_tokens for word in pattern_lower.split()):
                return random.choice(data["responses"]), 0  # Success: Reset fallback
    
    # Fallback responses
    fallback_responses = [
        "Sorry, I didn't understand that. Can you rephrase?",
        "I'm not sure about that—try asking about refunds, shipping, products, or support.",
        "Let me think... Could you provide more details?"
    ]
    response = random.choice(fallback_responses)
    new_fallback = fallback_count + 1
    
    # Escalate after 3 fallbacks
    if new_fallback >= 3:
        response += " It seems I can't help right now. Let me transfer you to human support at support@example.com or call 1800-000-000."
        new_fallback = 0  # Reset
    
    return response, new_fallback

# For console mode (optional—keeps backward compatibility)
def chat():
    kb = load_knowledge_base(KB_PATH)
    fallback_count = 0
    print("Bot: Hello! Type 'quit' to exit.")
    while True:
        user_input = input("You: ")
        if user_input.lower().strip() == "quit":
            print("Bot: Goodbye! Have a great day.")
            break
        response, fallback_count = get_response(user_input, kb, fallback_count)
        print(f"Bot: {response}")

if __name__ == "__main__":
    chat()