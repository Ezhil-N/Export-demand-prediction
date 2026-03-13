#!/usr/bin/env python3
"""
Run script for the AI Export Prediction System
"""

import os
import sys
from app import app

if __name__ == '__main__':
    # Create upload folder if it doesn't exist
    upload_folder = app.config.get('UPLOAD_FOLDER', 'uploads')
    os.makedirs(upload_folder, exist_ok=True)
    
    # Set debug mode
    debug_mode = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    print("=" * 50)
    print("AI Export Prediction System")
    print("=" * 50)
    print(f"Upload folder: {upload_folder}")
    print(f"Debug mode: {debug_mode}")
    print(f"Server will start at: http://127.0.0.1:5000")
    print("=" * 50)
    
    try:
        app.run(
            host='127.0.0.1',
            port=5000,
            debug=debug_mode,
            use_reloader=debug_mode
        )
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)