#!/usr/bin/env python3
"""
Build frontend and copy to backend static directory
"""
import shutil
import subprocess
from pathlib import Path


def main():
    print("🎨 Building frontend...")
    
    frontend_dir = Path(__file__).parent.parent / "frontend"
    backend_static = Path(__file__).parent.parent / "backend" / "static"
    
    # Clean backend static directory
    if backend_static.exists():
        shutil.rmtree(backend_static)
    backend_static.mkdir(parents=True, exist_ok=True)
    
    # Build frontend
    print("  Running npm build...")
    result = subprocess.run(
        ["npm", "run", "build"],
        cwd=str(frontend_dir),
        capture_output=True,
        text=True,
    )
    
    if result.returncode != 0:
        print(f"❌ Frontend build failed:")
        print(result.stderr)
        return False
    
    print("  ✅ Frontend built successfully")
    
    # Copy dist files to backend
    frontend_dist = frontend_dir / "dist"
    if frontend_dist.exists():
        shutil.copytree(frontend_dist, backend_static, dirs_exist_ok=True)
        print(f"  ✅ Copied frontend to backend/static/")
    
    # Count files
    file_count = len(list(backend_static.rglob("*")))
    print(f"\n✅ Build complete! {file_count} files in backend/static/")
    
    return True


if __name__ == "__main__":
    main()
