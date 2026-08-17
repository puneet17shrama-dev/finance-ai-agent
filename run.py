"""
Finance AI Agent - Application Launcher
Runs the FastAPI backend and serves the Web Dashboard locally.
Usage: python run.py
"""
import sys
import subprocess

def check_dependencies():
    """Verify that required packages are installed."""
    required = ["fastapi", "uvicorn", "pydantic", "dotenv"]
    missing = []
    for pkg in required:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)
    
    if missing:
        print("\n" + "=" * 60)
        print("[!] Missing Dependencies Detected:")
        print(f"    Missing packages: {', '.join(missing)}")
        print("    Installing automatically now...")
        print("=" * 60 + "\n")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("\n[OK] Dependencies installed successfully!\n")

def main():
    check_dependencies()
    import uvicorn
    from backend.config import settings

    print("\n" + "=" * 65)
    print(" Finance AI Agent (Version 0.1.0 - Modular Base)")
    print("=" * 65)
    print(f" -> Dashboard UI:      http://{settings.HOST}:{settings.PORT}")
    print(f" -> API Documentation: http://{settings.HOST}:{settings.PORT}/api/docs")
    print(f" -> AI Agent Provider: {settings.AI_PROVIDER}")
    print(f" -> Market Provider:   {settings.MARKET_DATA_PROVIDER}")
    print(" -> Press CTRL+C to stop the server at any time.")
    print("=" * 65 + "\n")

    uvicorn.run(
        "backend.app:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )

if __name__ == "__main__":
    main()
