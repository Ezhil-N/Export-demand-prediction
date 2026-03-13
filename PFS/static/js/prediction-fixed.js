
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
