#!/usr/bin/env python3
"""
Simple script to fix the "Failed to fetch" prediction error
"""

import requests
import json
import os

def test_flask_server():
    """Test if Flask server is running"""
    try:
        response = requests.get("http://localhost:5000", timeout=5)
        print(f"[OK] Flask server is running (Status: {response.status_code})")
        return True
    except requests.exceptions.ConnectionError:
        print("[ERROR] Flask server is not running!")
        print("Solution: Run 'python app.py' to start the server")
        return False
    except Exception as e:
        print(f"[ERROR] Server check failed: {e}")
        return False

def test_prediction_api():
    """Test the prediction API endpoint"""
    try:
        test_data = {
            "product": "Electronics",
            "country": "USA", 
            "quantity": 1000,
            "timeframe": 3
        }
        
        print("Testing prediction API...")
        response = requests.post(
            "http://localhost:5000/api/predict",
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        print(f"API Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("[OK] Prediction API is working!")
                print(f"Sample result: Demand={result.get('predicted_demand')}, Delivery={result.get('predicted_delivery_days')} days")
                return True
            else:
                print(f"[ERROR] API returned error: {result.get('error')}")
                return False
        else:
            print(f"[ERROR] API returned status {response.status_code}")
            print(f"Response: {response.text[:200]}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("[ERROR] Cannot connect to prediction API")
        return False
    except Exception as e:
        print(f"[ERROR] API test failed: {e}")
        return False

def create_fixed_js():
    """Create a fixed JavaScript file with better error handling"""
    
    fixed_js_content = '''
// Fixed prediction form with enhanced error handling
document.addEventListener('DOMContentLoaded', function() {
    console.log('Prediction form script loaded');
    
    const form = document.getElementById('predictionForm');
    if (!form) {
        console.error('Prediction form not found');
        return;
    }
    
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        console.log('Form submitted');
        
        const btn = document.getElementById('predictBtn');
        const originalText = btn.innerHTML;
        
        // Show loading state
        btn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
        btn.disabled = true;
        
        try {
            const formData = new FormData(this);
            const data = {
                product: formData.get('product'),
                country: formData.get('country'),
                quantity: formData.get('quantity') || 500,
                timeframe: formData.get('timeframe') || 3
            };
            
            console.log('Sending data:', data);
            
            // Enhanced fetch with better error handling
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 30000); // 30 second timeout
            
            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify(data),
                signal: controller.signal
            });
            
            clearTimeout(timeoutId);
            
            console.log('Response received:', response.status, response.statusText);
            
            if (!response.ok) {
                let errorMessage = `HTTP ${response.status}: ${response.statusText}`;
                try {
                    const errorData = await response.json();
                    errorMessage = errorData.error || errorMessage;
                } catch (e) {
                    const errorText = await response.text();
                    errorMessage = errorText || errorMessage;
                }
                throw new Error(errorMessage);
            }
            
            const result = await response.json();
            console.log('Result:', result);
            
            if (result.success) {
                displayResults(result, data);
                showMessage('success', 'Prediction completed successfully!');
            } else {
                throw new Error(result.error || 'Prediction failed');
            }
            
        } catch (error) {
            console.error('Prediction error:', error);
            
            let userMessage = 'Prediction failed. ';
            if (error.name === 'AbortError') {
                userMessage += 'Request timed out. Please try again.';
            } else if (error.message.includes('Failed to fetch')) {
                userMessage += 'Cannot connect to server. Make sure the Flask app is running on localhost:5000.';
            } else {
                userMessage += error.message;
            }
            
            showMessage('error', userMessage);
            
        } finally {
            // Reset button
            btn.innerHTML = originalText;
            btn.disabled = false;
        }
    });
});

function displayResults(result, data) {
    // Hide welcome message
    const welcomeMsg = document.getElementById('welcomeMessage');
    if (welcomeMsg) welcomeMsg.style.display = 'none';
    
    // Show results
    const resultsDiv = document.getElementById('predictionResults');
    if (resultsDiv) resultsDiv.style.display = 'block';
    
    // Update values
    updateElement('demandResult', result.predicted_demand?.toLocaleString() || 'N/A');
    updateElement('deliveryResult', result.predicted_delivery_days || 'N/A');
    updateElement('growthResult', `+${result.market_growth?.toFixed(1) || '0'}%`);
    
    // Update details
    updateElement('resultProduct', data.product);
    updateElement('resultCountry', data.country);
    updateElement('resultDate', new Date().toLocaleDateString());
    
    // Update confidence bar
    const confidenceBar = document.getElementById('confidenceBar');
    if (confidenceBar && result.confidence) {
        const percent = Math.round(result.confidence * 100);
        confidenceBar.style.width = percent + '%';
        confidenceBar.textContent = percent + '%';
    }
    
    console.log('Results displayed successfully');
}

function updateElement(id, value) {
    const element = document.getElementById(id);
    if (element) {
        element.textContent = value;
    } else {
        console.warn(`Element with id '${id}' not found`);
    }
}

function showMessage(type, message) {
    // Create toast notification
    const toast = document.createElement('div');
    toast.className = `alert alert-${type === 'error' ? 'danger' : 'success'} alert-dismissible fade show position-fixed`;
    toast.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    toast.innerHTML = `
        <strong>${type === 'error' ? 'Error' : 'Success'}:</strong> ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(toast);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (toast.parentNode) {
            toast.parentNode.removeChild(toast);
        }
    }, 5000);
}
'''
    
    # Create the fixed JS file
    js_dir = "static/js"
    if not os.path.exists(js_dir):
        os.makedirs(js_dir)
    
    js_path = os.path.join(js_dir, "prediction-fixed.js")
    with open(js_path, 'w', encoding='utf-8') as f:
        f.write(fixed_js_content)
    
    return js_path

def main():
    print("Export Prediction System - Error Fix Tool")
    print("=" * 50)
    
    # Test Flask server
    print("\n1. Checking Flask Server...")
    server_ok = test_flask_server()
    
    # Test prediction API
    print("\n2. Testing Prediction API...")
    api_ok = test_prediction_api()
    
    # Create fixed JavaScript
    print("\n3. Creating Fixed JavaScript...")
    js_path = create_fixed_js()
    print(f"[OK] Fixed JavaScript created: {js_path}")
    
    # Provide recommendations
    print("\n4. RECOMMENDATIONS:")
    print("-" * 30)
    
    if not server_ok:
        print("CRITICAL: Flask server is not running!")
        print("  -> Run: python app.py")
        print("  -> Make sure port 5000 is available")
        print("  -> Check for firewall/antivirus blocking")
    
    if not api_ok:
        print("CRITICAL: Prediction API is not working!")
        print("  -> Check Flask app logs for errors")
        print("  -> Verify /api/predict route exists")
        print("  -> Check for CORS issues")
    
    print("\nFRONTEND FIXES:")
    print(f"  -> Use the fixed JavaScript: {js_path}")
    print("  -> Add this to your HTML:")
    print(f'     <script src="{js_path}"></script>')
    print("  -> Remove or comment out the old prediction script")
    
    print("\nDEBUGGING TIPS:")
    print("  -> Open browser Developer Tools (F12)")
    print("  -> Check Console tab for JavaScript errors")
    print("  -> Check Network tab for failed requests")
    print("  -> Look for CORS errors in console")
    
    if server_ok and api_ok:
        print("\n[SUCCESS] All tests passed! The prediction system should work now.")
    else:
        print("\n[WARNING] Some issues found. Fix the above problems first.")

if __name__ == "__main__":
    main()