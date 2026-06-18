# Support Local LLM (Ollama) in Project Roaster

This plan details the changes required to support a local LLM provider (Ollama) in `InstaRoastBot`. This allows running the bot completely locally and for free without API keys, using lightweight models like Llama-3.2 (1B/3B) or Llama-3 (8B).

---

## User Review Required

> [!NOTE]
> * **Ollama Installation**: You will need [Ollama](https://ollama.com) installed and running locally on your PC.
> * **Model Pulling**: Before starting the bot with Ollama, you must run `ollama pull <model_name>` (e.g. `ollama pull llama3.2`) in your command prompt to download the model.

---

## Proposed Changes

### Configuration

#### [MODIFY] [.env.example](file:///c:/AntiGravity/InstaRoastBot/.env.example) & [.env](file:///c:/AntiGravity/InstaRoastBot/.env)
Add configuration variables to choose the provider and local model options:
```env
# LLM Provider selection: "gemini" or "ollama"
LLM_PROVIDER=gemini

# Ollama local settings (only required if LLM_PROVIDER=ollama)
OLLAMA_MODEL=llama3.2
OLLAMA_HOST=http://localhost:11434
```

---

### Core Components

#### [MODIFY] [app/orchestrator.py](file:///c:/AntiGravity/InstaRoastBot/app/orchestrator.py)
* Read `LLM_PROVIDER`, `OLLAMA_MODEL`, and `OLLAMA_HOST` from the environment.
* Update config validation: If `LLM_PROVIDER` is set to `"ollama"`, bypass the mandatory validation of `GEMINI_API_KEY`.
* Initialize `AIBrain` with the selected provider, model name, and Ollama host.

#### [MODIFY] [app/ai_brain.py](file:///c:/AntiGravity/InstaRoastBot/app/ai_brain.py)
* Refactor the `__init__` constructor of `AIBrain` to be backward-compatible while supporting Ollama initialization parameters:
  ```python
  def __init__(self, api_key: Optional[str] = None, provider: str = "gemini", model_name: Optional[str] = None, host: Optional[str] = None)
  ```
* Implement `_generate_ollama_roast(self, user_message: str, chat_history: List, attempt: int = 0) -> str` using the standard `requests` library to invoke the local Ollama chat completions endpoint (`/api/chat`).
* Refactor `generate_roast` to route calls dynamically to either Gemini or local Ollama based on the provider config, while preserving all retry mechanisms, word-boundary length trimming, and error fallbacks.

---

### Test Suite

#### [MODIFY] [tests/test_ai_brain.py](file:///c:/AntiGravity/InstaRoastBot/tests/test_ai_brain.py)
* Add unit tests verifying `AIBrain` initialization and generation logic under the `"ollama"` provider (using mock HTTP requests to prevent real local Ollama connection requirements).

#### [MODIFY] [tests/test_error_scenarios.py](file:///c:/AntiGravity/InstaRoastBot/tests/test_error_scenarios.py)
* Update error scenarios mock environments to cover Ollama connection failures and timeout fallbacks.

---

## Verification Plan

### Automated Tests
Run the entire pytest suite to ensure that both Gemini and Ollama paths are fully functional and pass:
```bash
python -m pytest
```

### Manual Verification
1. Run the local Ollama server and pull a model:
   ```bash
   ollama pull llama3.2
   ```
2. Update `.env`:
   ```env
   LLM_PROVIDER=ollama
   OLLAMA_MODEL=llama3.2
   ```
3. Run the bot and verify real-time DM roasts in the browser:
   ```bash
   python main.py
   ```
