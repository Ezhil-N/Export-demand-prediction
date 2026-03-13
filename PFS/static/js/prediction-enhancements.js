// Enhanced prediction page JavaScript with real API integration

function initializePredictionForm() {
    const form = document.getElementById('predictionForm');

    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        const btn = document.getElementById('predictBtn');
        const originalText = btn.innerHTML;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Unleashing Market Magic...';
        btn.disabled = true;

        // Add loading animation to the page
        showLoadingAnimation();

        const formData = new FormData(this);
        const data = {
            product: formData.get('product'),
            country: formData.get('country'),
            quantity: formData.get('quantity') || null,
            timeframe: formData.get('timeframe') || 3
        };

        try {
            // Make real API call to Flask backend
            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (!result.success) {
                throw new Error(result.error || 'Prediction failed');
            }

            // Hide loading animation
            hideLoadingAnimation();

            // Show results with animation
            document.getElementById('welcomeMessage').style.display = 'none';
            document.getElementById('predictionResults').style.display = 'block';
            document.getElementById('predictionChart').style.display = 'block';

            // Add success animation
            showSuccessAnimation();

            // Update result displays with animation
            animateNumber('demandResult', result.predicted_demand);
            animateNumber('deliveryResult', result.predicted_delivery_days);

            // Update additional result fields
            document.getElementById('resultProduct').textContent = data.product;
            document.getElementById('resultCountry').textContent = data.country;
            document.getElementById('resultDate').textContent = new Date().toLocaleDateString();

            // Update confidence bar
            const confidencePercent = Math.round(result.confidence * 100);
            const confidenceBar = document.getElementById('confidenceBar');
            if (confidenceBar) {
                confidenceBar.style.width = confidencePercent + '%';
                confidenceBar.textContent = confidencePercent + '%';
            }

            // Update market growth
            const growthResult = document.getElementById('growthResult');
            if (growthResult) {
                growthResult.textContent = '+' + result.market_growth.toFixed(1) + '%';
            }

            // Create forecast chart with real trend data
            createForecastChart(result.trend_data || [], result.predicted_demand, data.timeframe);

            // Add to recent predictions
            addToRecentPredictions(data, result);

            // Scroll to results with smooth animation
            setTimeout(() => {
                document.getElementById('predictionResults').scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }, 500);

            // Show AI-powered badge
            showAIPoweredBadge();

        } catch (error) {
            console.error('Prediction error:', error);
            hideLoadingAnimation();

            // Show error message
            const toast = document.createElement('div');
            toast.className = 'toast align-items-center text-white bg-danger border-0 position-fixed top-0 end-0 m-3';
            toast.setAttribute('role', 'alert');
            toast.innerHTML = `
                <div class="d-flex">
                    <div class="toast-body">
                        <i class="fas fa-exclamation-triangle me-2"></i>
                        Error: ${error.message}
                    </div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            `;
            document.body.appendChild(toast);
            const bsToast = new bootstrap.Toast(toast);
            bsToast.show();

            setTimeout(() => toast.remove(), 5000);
        } finally {
            btn.innerHTML = originalText;
            btn.disabled = false;
        }
    });
}

function showAIPoweredBadge() {
    // Add a temporary AI badge
    const badge = document.createElement('div');
    badge.className = 'position-fixed top-50 start-50 translate-middle badge bg-success fs-6 p-3 shadow-lg';
    badge.style.zIndex = '9999';
    badge.innerHTML = '<i class="fas fa-magic me-2"></i>Market Intelligence Unlocked!';
    document.body.appendChild(badge);

    setTimeout(() => {
        badge.style.animation = 'fadeOut 0.5s ease-out';
        setTimeout(() => badge.remove(), 500);
    }, 2000);
}

function showLoadingAnimation() {
    // Create loading overlay
    const overlay = document.createElement('div');
    overlay.id = 'loadingOverlay';
    overlay.className = 'position-fixed top-0 start-0 w-100 h-100 bg-dark bg-opacity-50 d-flex align-items-center justify-content-center';
    overlay.style.zIndex = '9999';
    overlay.innerHTML = `
        <div class="text-center text-white">
            <div class="spinner-border text-primary mb-3" style="width: 3rem; height: 3rem;" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
            <h5>🔮 Conjuring Market Insights</h5>
            <p class="mb-0">Our AI wizards are crafting your personalized forecast...</p>
            <div class="progress mt-3" style="width: 300px;">
                <div class="progress-bar progress-bar-striped progress-bar-animated bg-primary" style="width: 100%"></div>
            </div>
        </div>
    `;
    document.body.appendChild(overlay);
}

function hideLoadingAnimation() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.style.animation = 'fadeOut 0.3s ease-out';
        setTimeout(() => overlay.remove(), 300);
    }
}

function showSuccessAnimation() {
    // Create success particles
    for (let i = 0; i < 20; i++) {
        const particle = document.createElement('div');
        particle.className = 'position-fixed bg-success rounded-circle';
        particle.style.width = '8px';
        particle.style.height = '8px';
        particle.style.left = Math.random() * 100 + '%';
        particle.style.top = Math.random() * 100 + '%';
        particle.style.zIndex = '9999';
        particle.style.animation = `particleFloat ${1 + Math.random() * 2}s ease-out`;
        document.body.appendChild(particle);

        setTimeout(() => particle.remove(), 2000);
    }
}

function createForecastChart(trendData, baseDemand, timeframe) {
    const months = [];
    const forecastData = [];

    // Use real trend data if available, otherwise generate mock data
    if (trendData && Array.isArray(trendData) && trendData.length > 0) {
        console.log('Using API trend data:', trendData);
        trendData.forEach(item => {
            const monthLabel = new Date(item.month + '-01').toLocaleDateString('en-US', { month: 'short', year: 'numeric' });
            months.push(monthLabel);
            forecastData.push(item.demand);
        });
    } else {
        console.log('Generating fallback trend data');
        for (let i = 0; i < parseInt(timeframe); i++) {
            const date = new Date();
            date.setMonth(date.getMonth() + i);
            months.push(date.toLocaleDateString('en-US', { month: 'short', year: 'numeric' }));

            // Generate realistic forecast data with some variation
            const variation = (Math.random() - 0.5) * 0.3; // ±15% variation
            const trendFactor = 1 + (i * 0.02); // Slight upward trend
            forecastData.push(Math.round(baseDemand * trendFactor * (1 + variation)));
        }
    }
    
    console.log('Chart data - Months:', months, 'Forecast:', forecastData);
    
    const ctx = document.getElementById('forecastChart');
    
    if (!ctx) {
        console.error('Chart canvas not found');
        return;
    }
    
    // Ensure we have data to display
    if (months.length === 0 || forecastData.length === 0) {
        console.error('No chart data available');
        return;
    }
    
    // Destroy existing chart if it exists
    if (window.forecastChart && typeof window.forecastChart.destroy === 'function') {
        window.forecastChart.destroy();
    }
    
    // Check if Chart.js is loaded
    if (typeof Chart === 'undefined') {
        console.error('Chart.js not loaded');
        return;
    }
    
    window.forecastChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: months,
            datasets: [{
                label: 'Predicted Demand',
                data: forecastData,
                borderColor: 'rgb(99, 102, 241)',
                backgroundColor: 'rgba(99, 102, 241, 0.1)',
                tension: 0.4,
                fill: true,
                pointBackgroundColor: 'rgb(99, 102, 241)',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 6,
                pointHoverRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top',
                    labels: {
                        usePointStyle: true,
                        padding: 20,
                        font: {
                            weight: '500'
                        }
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#fff',
                    bodyColor: '#fff',
                    borderColor: 'rgba(99, 102, 241, 0.3)',
                    borderWidth: 1,
                    cornerRadius: 8,
                    displayColors: true,
                    callbacks: {
                        label: function(context) {
                            return 'Demand: ' + context.parsed.y.toLocaleString() + ' units';
                        },
                        title: function(context) {
                            return 'Forecast for ' + context[0].label;
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: {
                        display: false
                    },
                    ticks: {
                        font: {
                            weight: '500'
                        }
                    }
                },
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    },
                    ticks: {
                        font: {
                            weight: '500'
                        },
                        callback: function(value) {
                            return value.toLocaleString();
                        }
                    },
                    title: {
                        display: true,
                        text: 'Demand (Units)',
                        font: {
                            weight: '600'
                        }
                    }
                }
            },
            interaction: {
                intersect: false,
                mode: 'index'
            }
        }
    });
}

function animateNumber(elementId, targetValue) {
    const element = document.getElementById(elementId);
    let currentValue = 0;
    const increment = targetValue / 50;
    const timer = setInterval(() => {
        currentValue += increment;
        if (currentValue >= targetValue) {
            currentValue = targetValue;
            clearInterval(timer);
        }
        element.textContent = Math.floor(currentValue).toLocaleString();
    }, 30);
}

// Initialize form when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    initializePredictionForm();
    console.log('Prediction form initialized');
});

function addToRecentPredictions(data, result) {
    const container = document.getElementById('recentPredictions');
    
    // Create new prediction entry
    const predictionHtml = `
        <div class="border-bottom pb-3 mb-3 prediction-item" style="animation: slideInRight 0.5s ease-out;">
            <div class="d-flex justify-content-between align-items-start">
                <div class="flex-grow-1">
                    <div class="d-flex align-items-center mb-2">
                        <i class="fas fa-box text-primary me-2"></i>
                        <strong>${data.product}</strong>
                        <i class="fas fa-arrow-right text-muted mx-2"></i>
                        <span class="badge bg-light text-dark">${data.country}</span>
                    </div>
                    <div class="small text-muted">
                        <i class="fas fa-chart-line me-1"></i>
                        Demand: <strong>${result.predicted_demand.toLocaleString()}</strong> | 
                        <i class="fas fa-shipping-fast me-1"></i>
                        Delivery: <strong>${result.predicted_delivery_days} days</strong>
                    </div>
                </div>
                <small class="text-muted">${new Date().toLocaleDateString()}</small>
            </div>
        </div>
    `;
    
    // If this is the first prediction, clear the empty message
    if (container.querySelector('.fa-clock')) {
        container.innerHTML = '';
    }
    
    // Add new prediction at the top
    container.insertAdjacentHTML('afterbegin', predictionHtml);
    
    // Keep only the last 5 predictions
    const predictions = container.children;
    while (predictions.length > 5) {
        predictions[predictions.length - 1].remove();
    }
}

function createParticleBackground() {
    // Optional: Create particle background effect
    const canvas = document.createElement('div');
    canvas.className = 'position-fixed top-0 start-0 w-100 h-100';
    canvas.style.pointerEvents = 'none';
    canvas.style.zIndex = '-1';
    canvas.style.opacity = '0.1';
    // This is optional - you can add particle effects here
}

// Ensure charts are always displayed
function ensureChartsDisplay(result, data) {
    console.log('Ensuring charts are displayed...');
    
    // Check if AI charts are available
    if (result.ai_charts && Object.keys(result.ai_charts).length > 0) {
        console.log('Displaying AI charts:', Object.keys(result.ai_charts));
        
        const chartMappings = {
            'market_opportunity': 'demandChart',
            'risk_assessment': 'metricsChart', 
            'growth_projection': 'shareChart',
            'competitive_positioning': 'riskChart'
        };
        
        let chartsDisplayed = 0;
        Object.entries(chartMappings).forEach(([aiKey, canvasId]) => {
            if (result.ai_charts[aiKey] && result.ai_charts[aiKey].length > 0) {
                const canvas = document.getElementById(canvasId);
                if (canvas) {
                    const container = canvas.closest('.card-body');
                    if (container) {
                        container.innerHTML = `
                            <img src="data:image/png;base64,${result.ai_charts[aiKey]}" 
                                 style="width:100%; height:auto; max-height:280px; object-fit:contain;" 
                                 alt="Market Intelligence Chart"
                                 class="ai-chart-image">
                        `;
                        console.log(`Displayed ${aiKey} chart`);
                        chartsDisplayed++;
                    }
                }
            }
        });
        
        if (chartsDisplayed > 0) {
            console.log(`Successfully displayed ${chartsDisplayed} AI charts`);
            return;
        }
    }
    
    // Fallback to Chart.js if no AI charts
    console.log('No AI charts available, creating Chart.js charts');
    setTimeout(() => {
        createFallbackCharts(result, data);
    }, 500);
}

function createFallbackCharts(result, data) {
    console.log('Creating fallback Chart.js charts');
    
    if (typeof Chart === 'undefined') {
        console.error('Chart.js not loaded');
        return;
    }
    
    try {
        // Clear existing charts
        ['demandChart', 'metricsChart', 'shareChart', 'riskChart'].forEach(id => {
            const existingChart = Chart.getChart(id);
            if (existingChart) existingChart.destroy();
        });
        
        // 1. Demand Chart
        const demandCtx = document.getElementById('demandChart');
        if (demandCtx) {
            new Chart(demandCtx, {
                type: 'line',
                data: {
                    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                    datasets: [{
                        label: 'Demand Forecast',
                        data: [
                            result.predicted_demand * 0.9,
                            result.predicted_demand * 0.95,
                            result.predicted_demand,
                            result.predicted_demand * 1.05,
                            result.predicted_demand * 1.1,
                            result.predicted_demand * 1.15
                        ],
                        borderColor: '#3b82f6',
                        backgroundColor: 'rgba(59, 130, 246, 0.1)',
                        fill: true,
                        tension: 0.4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: { y: { beginAtZero: true } }
                }
            });
        }
        
        // 2. Metrics Chart
        const metricsCtx = document.getElementById('metricsChart');
        if (metricsCtx) {
            new Chart(metricsCtx, {
                type: 'bar',
                data: {
                    labels: ['Demand', 'Delivery', 'Growth', 'Risk'],
                    datasets: [{
                        data: [
                            Math.round(result.predicted_demand / 100),
                            result.predicted_delivery_days,
                            Math.round(result.market_growth || 15),
                            30
                        ],
                        backgroundColor: ['#10b981', '#f59e0b', '#8b5cf6', '#ef4444']
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } }
                }
            });
        }
        
        // 3. Share Chart
        const shareCtx = document.getElementById('shareChart');
        if (shareCtx) {
            new Chart(shareCtx, {
                type: 'doughnut',
                data: {
                    labels: ['Your Product', 'Competitor A', 'Competitor B', 'Others'],
                    datasets: [{
                        data: [35, 25, 20, 20],
                        backgroundColor: ['#10b981', '#ef4444', '#f59e0b', '#6b7280']
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false
                }
            });
        }
        
        // 4. Risk Chart
        const riskCtx = document.getElementById('riskChart');
        if (riskCtx) {
            new Chart(riskCtx, {
                type: 'scatter',
                data: {
                    datasets: [{
                        label: 'Market Position',
                        data: [{ x: 30, y: 75 }],
                        backgroundColor: '#10b981',
                        pointRadius: 12
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        x: { title: { display: true, text: 'Risk Level (%)' }, min: 0, max: 100 },
                        y: { title: { display: true, text: 'Opportunity (%)' }, min: 0, max: 100 }
                    }
                }
            });
        }
        
        console.log('Fallback charts created successfully');
        
    } catch (error) {
        console.error('Error creating fallback charts:', error);
    }
}