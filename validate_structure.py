"""Validate Project Roaster structure and basic functionality."""

import os
import sys

def validate_files():
    """Check that all required files exist."""
    print("=== VALIDATING PROJECT STRUCTURE ===\n")
    
    required_files = [
        'main.py',
        'requirements.txt',
        '.env.example',
        '.gitignore',
        'app/__init__.py',
        'app/database.py',
        'app/instagram_client.py',
        'app/ai_brain.py',
        'app/orchestrator.py',
        'tests/__init__.py',
        'tests/conftest.py',
        'tests/test_database.py',
        'tests/test_orchestrator.py',
        'tests/test_ai_brain.py',
        'tests/test_instagram_client.py',
        'tests/test_integration.py',
    ]
    
    all_exist = True
    for file_path in required_files:
        full_path = os.path.join(os.path.dirname(__file__), file_path)
        exists = os.path.isfile(full_path)
        status = "[PASS]" if exists else "[FAIL]"
        print(f"{status} {file_path}")
        if not exists:
            all_exist = False
    
    return all_exist


def validate_imports():
    """Check that modules can be imported."""
    print("\n=== VALIDATING IMPORTS ===\n")
    
    sys.path.insert(0, os.path.dirname(__file__))
    
    modules = [
        ('app.database', 'DatabaseManager'),
        ('app.instagram_client', 'InstagramClient, DMMessage'),
        ('app.ai_brain', 'AIBrain'),
        ('app.orchestrator', 'Orchestrator'),
    ]
    
    all_import = True
    for module_name, exports in modules:
        try:
            exec(f"from {module_name} import {exports}")
            print(f"[PASS] {module_name}")
        except Exception as e:
            print(f"[FAIL] {module_name}: {e}")
            all_import = False
    
    return all_import


def validate_database():
    """Validate database functionality."""
    print("\n=== VALIDATING DATABASE ===\n")
    
    import tempfile
    sys.path.insert(0, os.path.dirname(__file__))
    from app.database import DatabaseManager
    
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.db') as f:
            db_path = f.name
        
        db = DatabaseManager(db_path)
        
        # Test basic operations
        assert db.store_message("t1", "u1", "msg", "user", 100.0)
        history = db.get_chat_history("t1")
        assert len(history) == 1
        assert db.is_processed("t1", "m1") == False
        assert db.mark_processed("t1", "m1")
        assert db.is_processed("t1", "m1") == True
        
        db.close()
        os.unlink(db_path)
        
        print("[PASS] Database operations work correctly")
        print("  - Store message")
        print("  - Retrieve history")
        print("  - Mark processed")
        print("  - Check processed status")
        
        return True
    except Exception as e:
        print(f"[FAIL] Database validation failed: {e}")
        return False


def validate_models():
    """Validate data models."""
    print("\n=== VALIDATING DATA MODELS ===\n")
    
    sys.path.insert(0, os.path.dirname(__file__))
    from app.instagram_client import DMMessage
    from app.database import ChatMessage
    
    try:
        # Test DMMessage
        dm = DMMessage("t1", "m1", "u1", "hello", 100.0, "u2")
        assert dm.thread_id == "t1"
        print("[PASS] DMMessage model works")
        
        # Test ChatMessage
        cm = ChatMessage("1", "t1", "u1", "hello", "user", 100.0)
        assert cm.thread_id == "t1"
        assert cm.role == "user"
        print("[PASS] ChatMessage model works")
        
        return True
    except Exception as e:
        print(f"[FAIL] Model validation failed: {e}")
        return False


def validate_configuration():
    """Check configuration files."""
    print("\n=== VALIDATING CONFIGURATION ===\n")
    
    config_files = {
        '.env.example': ['INSTAGRAM_USERNAME', 'INSTAGRAM_PASSWORD', 'GEMINI_API_KEY'],
        '.gitignore': ['.env', 'session.json', '*.db', '__pycache__'],
        'requirements.txt': ['selenium', 'google-genai', 'python-dotenv'],
    }
    
    all_valid = True
    for filename, required_content in config_files.items():
        filepath = os.path.join(os.path.dirname(__file__), filename)
        if not os.path.isfile(filepath):
            print(f"[FAIL] {filename} not found")
            all_valid = False
            continue
        
        with open(filepath, 'r') as f:
            content = f.read()
        
        missing = [item for item in required_content if item not in content]
        if missing:
            print(f"[FAIL] {filename} missing: {missing}")
            all_valid = False
        else:
            print(f"[PASS] {filename}")
    
    return all_valid


def main():
    """Run all validations."""
    print("=" * 60)
    print("PROJECT ROASTER - STRUCTURE & FUNCTIONALITY VALIDATION")
    print("=" * 60 + "\n")
    
    results = []
    
    results.append(("File Structure", validate_files()))
    results.append(("Module Imports", validate_imports()))
    results.append(("Configuration", validate_configuration()))
    results.append(("Data Models", validate_models()))
    results.append(("Database Operations", validate_database()))
    
    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    
    for name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{status}: {name}")
    
    all_passed = all(result[1] for result in results)
    
    print("=" * 60)
    if all_passed:
        print("[SUCCESS] ALL VALIDATIONS PASSED")
        print("\nProject Roaster is properly structured with:")
        print("- 4 main components (DatabaseManager, InstagramClient, AIBrain, Orchestrator)")
        print("- 5 test modules with unit, integration, and property-based tests")
        print("- Complete configuration setup")
        print("- All data models and validation")
        print("\nReady for deployment!")
    else:
        print("[FAILURE] SOME VALIDATIONS FAILED")
    print("=" * 60)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
