# test_import.py
try:
    from db_config import db
    print("✓ db_config import successful")
except ImportError as e:
    print(f"✗ db_config import failed: {e}")

try:
    from extensions import db
    print("✓ extensions import successful")
except ImportError as e:
    print(f"✗ extensions import failed: {e}")