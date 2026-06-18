import os
import sys
from dotenv import load_dotenv
from app.ai_brain import AIBrain

# Load .env file
load_dotenv()

provider = os.getenv("LLM_PROVIDER", "gemini")
api_key = os.getenv("GEMINI_API_KEY")
model_name = os.getenv("OLLAMA_MODEL")
host = os.getenv("OLLAMA_HOST")

print(f"Initializing AIBrain with provider: {provider}...")
try:
    brain = AIBrain(api_key=api_key, provider=provider, model_name=model_name, host=host)
except Exception as e:
    print(f"Error initializing AIBrain: {e}")
    sys.exit(1)

print("\n=== InstaRoastBot Prompt Test Tool ===")
print("Type a message to test how savage the roast is. Press Ctrl+C to exit.")
print("-" * 50)

while True:
    try:
        user_msg = input("\nEnter message to roast: ")
        if not user_msg.strip():
            continue
        roast = brain.generate_roast(user_msg, [])
        print(f"Bot Roast: {roast}")
    except KeyboardInterrupt:
        print("\nExiting...")
        break
    except Exception as e:
        print(f"Error generating roast: {e}")
