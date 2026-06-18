# InstaRoastBot Pre-Deployment Checklist

Before deploying the bot to a production environment, verify that all quality gates are satisfied by ticking off the items below:

---

## 1. Automated Verification (All Green)
- [x] **Unit & Component Tests**: Run `python -m pytest tests/test_database.py tests/test_ai_brain.py tests/test_orchestrator.py -v` and verify all 33 tests pass.
- [x] **Integration Tests**: Run `python -m pytest tests/test_integration.py -v` and verify all 7 tests pass.
- [x] **Error Scenario Tests**: Run `python -m pytest tests/test_error_scenarios.py -v` and verify all 8 tests pass.
- [x] **Hypothesis Property Tests**: All 15 properties are tested successfully without timeout/deadline violations.
- [x] **Structure Validation**: Run `python validate_structure.py` and ensure the validator outputs `ALL VALIDATIONS PASSED`.

---

## 2. Code Quality & Constraints
- [x] **Response Length Constraint**: The AI response trimming logic guarantees generated roasts are ≤ 255 characters (including appended ellipsis `...`).
- [x] **Chat History Ordering**: The SQL query retrieves the *most recent* (newest) messages and sorts them chronologically (ascending) for Gemini context.
- [x] **Idempotency**: Message processing round-trip prevents duplicate processing of already handled messages.

---

## 3. Configuration & Secrets
- [x] **Environment Template**: `.env.example` is complete and does not contain any real API keys or passwords.
- [x] **Git Ignored Files**: Ensure `.env`, `session.json`, `roaster.db`, and `roaster.log` are listed in `.gitignore` to prevent leaking secrets to version control.
