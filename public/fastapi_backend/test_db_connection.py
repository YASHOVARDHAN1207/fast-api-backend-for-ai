#!/usr/bin/env python3
"""
Test database connection script
Run this to verify your .env file and database setup
"""

import asyncio
import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from config import settings
from database import engine


async def test_connection():
    """Test database connection"""
    print("\n" + "="*60)
    print("DATABASE CONNECTION TEST")
    print("="*60)
    
    # Check if .env exists
    env_path = Path(__file__).parent / ".env"
    if not env_path.exists():
        print("\n❌ ERROR: .env file not found!")
        print(f"   Expected location: {env_path}")
        print("\n   How to fix:")
        print("   1. Read: /DATABASE_CONNECTION_FIX.md")
        print("   2. Or copy from: /COPY_THIS_ENV_FILE.txt")
        return False
    
    print("\n✓ .env file found")
    
    # Print connection details (redacted)
    db_url = settings.DATABASE_URL
    # Redact password
    if "@" in db_url:
        before_at, after_at = db_url.split("@", 1)
        before_creds, creds = before_at.rsplit("://", 1)
        if ":" in creds:
            user, _ = creds.split(":", 1)
            redacted = f"{before_creds}://{user}:***@{after_at}"
        else:
            redacted = f"{before_creds}://{creds}:***@{after_at}"
    else:
        redacted = db_url
    
    print(f"\n📍 Connection String: {redacted}")
    print(f"   Host: {db_url.split('@')[1].split(':')[0] if '@' in db_url else 'unknown'}")
    print(f"   Port: {db_url.split(':')[-1].split('/')[0] if ':' in db_url else 'unknown'}")
    
    # Try to connect
    print("\n🔄 Testing connection...")
    try:
        async with engine.connect() as conn:
            result = await conn.execute("SELECT 1")
            print("✓ Successfully connected to database!")
            print(f"   Query result: {result.scalar()}")
            return True
    
    except Exception as e:
        print(f"\n❌ Connection Failed!")
        print(f"   Error: {str(e)}")
        
        # Helpful error messages
        if "Connection refused" in str(e):
            print("\n   💡 Troubleshooting:")
            print("      - Is PostgreSQL/Docker running?")
            print("      - Is the host/port correct in DATABASE_URL?")
            print("      - Read: /DATABASE_CONNECTION_FIX.md")
        
        elif "authentication failed" in str(e).lower():
            print("\n   💡 Troubleshooting:")
            print("      - Username/password in DATABASE_URL is wrong")
            print("      - Check your .env file")
            print("      - Read: /DATABASE_CONNECTION_FIX.md")
        
        elif "does not exist" in str(e).lower():
            print("\n   💡 Troubleshooting:")
            print("      - Database doesn't exist")
            print("      - Create it with: createdb voice_bot_db")
            print("      - Read: /DATABASE_CONNECTION_FIX.md")
        
        return False


async def test_schema():
    """Test if tables can be created"""
    if not await test_connection():
        return False
    
    print("\n🔄 Testing schema creation...")
    try:
        from database import init_db
        await init_db()
        print("✓ Successfully created/verified database tables!")
        return True
    
    except Exception as e:
        print(f"❌ Schema creation failed: {str(e)}")
        return False


async def main():
    """Main test function"""
    connection_ok = await test_connection()
    
    if connection_ok:
        schema_ok = await test_schema()
        
        if schema_ok:
            print("\n" + "="*60)
            print("✓ ALL TESTS PASSED!")
            print("="*60)
            print("\nYou can now run: uvicorn main:app --reload")
            print("\n")
            return 0
    
    print("\n" + "="*60)
    print("❌ TESTS FAILED")
    print("="*60)
    print("\nFix the errors above, then run this script again.")
    print("Or read: /DATABASE_CONNECTION_FIX.md\n")
    return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
