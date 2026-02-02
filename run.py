#!/usr/bin/env python3
"""
Simple startup script for the Document Processing System
This handles the PYTHONPATH automatically
"""

import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Now we can import and run the main application
if __name__ == "__main__":
    from src.main import app
    import uvicorn
    
    # Run the application
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=[str(project_root)]
    )
