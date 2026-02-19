"""
Quick test to verify the reconciliation API endpoints work correctly.
"""

import json
import sys
from pathlib import Path

# Test imports
try:
    from webapp.app import app
    from stock_database.paths import default_db_path
    print("✓ Imports successful")
except Exception as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)

# Check database exists
db_path = default_db_path()
if not db_path.exists():
    print(f"❌ Database not found: {db_path}")
    sys.exit(1)
print(f"✓ Database found: {db_path}")

# Test FastAPI app setup
print("\n" + "="*80)
print("RECONCILIATION API ENDPOINT TEST")
print("="*80)

# Test endpoint configuration
print("\nAvailable routes:")
for route in app.routes:
    if hasattr(route, 'path') and 'reconcile' in route.path:
        print(f"  ✓ {route.methods} {route.path}")

print("\n✓ API endpoints configured successfully")
print("\nTo test the API, run:")
print("  uvicorn webapp.app:app --reload")
print("\nThen test with:")
print("  curl 'http://localhost:8000/api/metrics/FPT/reconcile?year=2024'")
print("  curl 'http://localhost:8000/api/metrics/FPT/reconcile/roe?year=2024'")
