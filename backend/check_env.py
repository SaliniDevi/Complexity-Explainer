"""
Diagnostic script to check .env file
"""
from pathlib import Path

backend_dir = Path(__file__).parent
env_file = backend_dir / ".env"

print("=" * 60)
print("ENV FILE DIAGNOSTIC")
print("=" * 60)
print()

# Check if file exists
print(f"1. File location: {env_file}")
print(f"   Exists: {env_file.exists()}")
print()

if env_file.exists():
    # Check file size
    size = env_file.stat().st_size
    print(f"2. File size: {size} bytes")
    print()
    
    # Read and display content
    print("3. File content:")
    print("-" * 60)
    try:
        with open(env_file, 'r', encoding='utf-8') as f:
            content = f.read()
            print(content)
    except Exception as e:
        print(f"Error reading file: {e}")
        try:
            with open(env_file, 'r', encoding='utf-16') as f:
                content = f.read()
                print(content)
                print("\n⚠️  WARNING: File is UTF-16 encoded, should be UTF-8!")
        except:
            print(f"Could not read file with any encoding")
    print("-" * 60)
    print()
    
    # Check for common issues
    print("4. Checking for common issues:")
    try:
        with open(env_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        issues = []
        for i, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
                
            # Check for spaces around =
            if ' = ' in line:
                issues.append(f"   Line {i}: Has spaces around '=' - {line[:50]}")
            
            # Check for quotes
            if line.count('"') > 0 or line.count("'") > 0:
                issues.append(f"   Line {i}: Has quotes (not needed) - {line[:50]}")
            
            # Check if it has =
            if '=' not in line:
                issues.append(f"   Line {i}: Missing '=' sign - {line[:50]}")
        
        if issues:
            print("   ❌ Issues found:")
            for issue in issues:
                print(issue)
        else:
            print("   ✅ No obvious formatting issues")
    except Exception as e:
        print(f"   Error checking: {e}")
    print()
    
    # Try to load with python-dotenv
    print("5. Testing with python-dotenv:")
    try:
        from dotenv import dotenv_values
        values = dotenv_values(env_file)
        print(f"   Found {len(values)} variables:")
        for key in values.keys():
            value = values[key]
            if key.upper() in ['DATABASE_URL', 'OPENAI_API_KEY']:
                # Mask sensitive values
                if value:
                    masked = value[:10] + "..." if len(value) > 10 else value
                    print(f"   ✅ {key} = {masked}")
                else:
                    print(f"   ❌ {key} = (empty)")
            else:
                print(f"   ✅ {key} = {value}")
    except ImportError:
        print("   python-dotenv not installed, skipping")
    except Exception as e:
        print(f"   Error: {e}")
    print()
    
    # Try to load with pydantic-settings
    print("6. Testing with pydantic-settings:")
    try:
        from app.config import Settings
        settings = Settings()
        print("   ✅ Configuration loaded successfully!")
        print(f"   DATABASE_URL: {settings.database_url[:30]}...")
        print(f"   OPENAI_API_KEY: {settings.openai_api_key[:10]}...")
    except Exception as e:
        print(f"   ❌ Failed to load: {e}")
    print()

else:
    print("❌ .env file does not exist!")
    print()
    print("Create it with:")
    print("   notepad .env")
    print()
    print("And add these lines (replace YOUR_PASSWORD and YOUR_API_KEY):")
    print()
    print("DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5432/complexity_explainer")
    print("OPENAI_API_KEY=sk-YOUR_API_KEY")
    print("LLM_TIMEOUT=30")
    print("CORS_ORIGINS=http://localhost:5173,http://localhost:3000")
    print("LOG_LEVEL=INFO")
    print("RATE_LIMIT_PER_MINUTE=100")

print("=" * 60)
