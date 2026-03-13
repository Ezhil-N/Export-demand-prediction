/**
 * Chart Display Manager for Market Intelligence Report
 * Ensures charts are always displayed during prediction
 */

class ChartDisplayManager {
    constructor() {
        this.chartContainers = {
            'demandChart': 'Market Opportunity Analysis',
            'metricsChart': 'Risk Assessment Matrix', 
            'shareChart': 'Growth Projection Analysis',
            'riskChart': 'Competitive Positioning'
        };
        this.chartsDisplayed = false;
        this.retryCount = 0;
        this.maxRetries = 3;
    }

    /**
     * Main method to ensure charts are displayed
     */
    async ensureChartsDisplay(result, formData) {
        console.log('🎯 ChartDisplayManager: Ensuring charts are displayed');
        
        try {
            // Method 1: Try AI-generated charts first
            if (await this.displayAICharts(result)) {
                console.log('✅ AI charts displayed successfully');
                this.displaySumGraphs(result);
                return true;
            }

            // Method 2: Try matplotlib charts
            if (await this.displayMatplotlibCharts(result)) {
                console.log('✅ Matplotlib charts displayed successfully');
                return true;
            }

            // Method 3: Fallback to Chart.js
            if (await this.displayChartJSCharts(result, formData)) {
                console.log('✅ Chart.js charts displayed successfully');
                return true;
            }

            // Method 4: Last resort - static placeholder charts
            this.displayPlaceholderCharts(result, formData);
            console.log('⚠️ Placeholder charts displayed as fallback');
            return true;

        } catch (error) {
            console.error('❌ Chart display error:', error);
            this.displayErrorCharts();
            return false;
        }
    }

    /**
     * Display AI-generated charts from backend
     */
    async displayAICharts(result) {
        if (!result.ai_charts || Object.keys(result.ai_charts).length === 0) {
            console.log('No AI charts available');
            return false;
        }

        console.log('📊 Displaying AI-generated charts:', Object.keys(result.ai_charts));

        const chartMappings = {
            'market_opportunity': 'demandChart',
            'risk_assessment': 'metricsChart',
            'growth_projection': 'shareChart', 
            'competitive_positioning': 'riskChart'
        };

        let chartsDisplayed = 0;

        for (const [aiKey, canvasId] of Object.entries(chartMappings)) {
            if (result.ai_charts[aiKey] && result.ai_charts[aiKey].length > 0) {
                const success = this.replaceCanvasWithImage(canvasId, result.ai_charts[aiKey], this.chartContainers[canvasId]);
                if (success) {
                    chartsDisplayed++;
                    console.log(`✅ Displayed ${aiKey} chart`);
                }
            }
        }

        this.chartsDisplayed = chartsDisplayed > 0;
        return this.chartsDisplayed;
    }

    /**
     * Display matplotlib charts
     */
    async displayMatplotlibCharts(result) {
        const matplotlibCharts = {
            'market_intelligence_main': 'demandChart',
            'trend_analysis': 'metricsChart',
            'supply_chain_analytics': 'shareChart',
            'ml_analytics_dashboard': 'riskChart'
        };

        let chartsDisplayed = 0;

        for (const [chartKey, canvasId] of Object.entries(matplotlibCharts)) {
            if (result.ai_charts && result.ai_charts[chartKey] && result.ai_charts[chartKey].length > 0) {
                const success = this.replaceCanvasWithImage(canvasId, result.ai_charts[chartKey], this.chartContainers[canvasId]);
                if (success) {
                    chartsDisplayed++;
                    console.log(`✅ Displayed matplotlib ${chartKey} chart`);
                }
            }
        }

        return chartsDisplayed > 0;
    }

    /**
     * Display Chart.js interactive charts
     */
    async displayChartJSCharts(result, formData) {
        if (typeof Chart === 'undefined') {
            console.error('Chart.js not loaded');
            return false;
        }

        console.log('📈 Creating Chart.js interactive charts');

        try {
            // Clear existing charts
            Object.keys(this.chartContainers).forEach(canvasId => {
                const existingChart = Chart.getChart(canvasId);
                if (existingChart) {
                    existingChart.destroy();
                }
            });

            // Wait for DOM to be ready
            await this.waitForElements(Object.keys(this.chartContainers));

            // Create charts
            this.createDemandChart(result, formData);
            this.createMetricsChart(result);
            this.createShareChart(result);
            this.createRiskChart(result);

            this.chartsDisplayed = true;
            return true;

        } catch (error) {
            console.error('Chart.js creation error:', error);
            return false;
        }
    }

    /**
     * Display placeholder charts when all else fails
     */
    displayPlaceholderCharts(result, formData) {
        console.log('🔄 Displaying placeholder charts');

        Object.entries(this.chartContainers).forEach(([canvasId, title]) => {
            const canvas = document.getElementById(canvasId);
            if (canvas) {
                const container = canvas.closest('.card-body');
                if (container) {
                    container.innerHTML = `
                        <div class="d-flex align-items-center justify-content-center" style="height: 250px;">
                            <div class="text-center">
                                <div class="spinner-border text-primary mb-3" role="status">
                                    <span class="visually-hidden">Loading...</span>
                                </div>
                                <h6 class="text-muted">${title}</h6>
                                <p class="small text-muted mb-0">Chart loading...</p>
                                <button class="btn btn-sm btn-outline-primary mt-2" onclick="chartManager.retryCharts()">
                                    <i class="fas fa-refresh me-1"></i>Retry
                                </button>
                            </div>
                        </div>
                    `;
                }
            }
        });

        // Auto-retry after 3 seconds
        setTimeout(() => {
            if (this.retryCount < this.maxRetries) {
                this.retryCharts();
            }
        }, 3000);
    }

    /**
     * Display error state for charts
     */
    displayErrorCharts() {
        console.log('❌ Displaying error charts');

        Object.entries(this.chartContainers).forEach(([canvasId, title]) => {
            const canvas = document.getElementById(canvasId);
            if (canvas) {
                const container = canvas.closest('.card-body');
                if (container) {
                    container.innerHTML = `
                        <div class="d-flex align-items-center justify-content-center" style="height: 250px;">
                            <div class="text-center">
                                <i class="fas fa-exclamation-triangle text-warning fa-3x mb-3"></i>
                                <h6 class="text-muted">${title}</h6>
                                <p class="small text-muted mb-0">Chart unavailable</p>
                                <button class="btn btn-sm btn-outline-secondary mt-2" onclick="chartManager.retryCharts()">
                                    <i class="fas fa-refresh me-1"></i>Try Again
                                </button>
                            </div>
                        </div>
                    `;
                }
            }
        });
    }

    /**
     * Display Sum Graphs from Market Intelligence Report
     */
    displaySumGraphs(result) {
        if (!result.ai_charts) return;

        console.log('📊 Displaying Sum Graphs from Market Intelligence Report');

        const sumGraphKeys = {
            'comprehensive_sum_analysis': {
                title: 'Comprehensive Sum Analysis',
                icon: 'fas fa-chart-area',
                color: 'bg-primary'
            },
            'quarterly_sum_analysis': {
                title: 'Quarterly Sum Analysis',
                icon: 'fas fa-calendar-alt', 
                color: 'bg-success'
            },
            'market_penetration_sum': {
                title: 'Market Penetration Sum',
                icon: 'fas fa-target',
                color: 'bg-info'
            }
        };

        const sumGraphsContainer = document.getElementById('sumGraphsContainer');
        const sumGraphsSection = document.getElementById('sumGraphsSection');

        if (!sumGraphsContainer || !sumGraphsSection) {
            console.log('Sum graphs containers not found');
            return;
        }

        sumGraphsContainer.innerHTML = '';
        let sumGraphsFound = 0;

        Object.entries(sumGraphKeys).forEach(([key, config]) => {
            if (result.ai_charts[key] && result.ai_charts[key].length > 0) {
                const graphCard = `
                    <div class="col-lg-6 mb-4">
                        <div class="card border-0 shadow-lg sum-graph-card">
                            <div class="card-header ${config.color} text-white">
                                <h6 class="mb-0 fw-bold">
                                    <i class="${config.icon} me-2"></i>${config.title}
                                </h6>
                            </div>
                            <div class="card-body p-3">
                                <img src="data:image/png;base64,${result.ai_charts[key]}" 
                                     style="width:100%; height:auto; max-height:400px; object-fit:contain;" 
                                     alt="${config.title}"
                                     class="sum-graph-image"
                                     onload="console.log('Sum graph loaded: ${config.title}')"
                                     onerror="this.style.display='none'; this.parentElement.innerHTML='<p class=\\"text-muted text-center\\">Chart generation failed</p>';">
                            </div>
                        </div>
                    </div>
                `;
                
                sumGraphsContainer.insertAdjacentHTML('beforeend', graphCard);
                sumGraphsFound++;
                console.log(`✅ Added ${config.title} sum graph`);
            }
        });

        if (sumGraphsFound > 0) {
            sumGraphsSection.style.display = 'block';
            console.log(`✅ Displayed ${sumGraphsFound} sum graphs`);
            
            // Animate sum graphs
            setTimeout(() => {
                const sumImages = document.querySelectorAll('.sum-graph-image');
                sumImages.forEach((img, index) => {
                    img.style.opacity = '0';
                    img.style.transform = 'translateY(20px)';
                    img.style.transition = 'all 0.6s ease';
                    
                    setTimeout(() => {
                        img.style.opacity = '1';
                        img.style.transform = 'translateY(0)';
                    }, index * 200);
                });
            }, 100);
        } else {
            sumGraphsSection.style.display = 'none';
            console.log('No sum graphs available');
        }
    }

    /**
     * Replace canvas with image
     */
    replaceCanvasWithImage(canvasId, imageData, title) {
        try {
            const canvas = document.getElementById(canvasId);
            if (!canvas) {
                console.error(`Canvas ${canvasId} not found`);
                return false;
            }

            const container = canvas.closest('.card-body');
            if (!container) {
                console.error(`Container for ${canvasId} not found`);
                return false;
            }

            container.innerHTML = `
                <div class="chart-image-container">
                    <img src="data:image/png;base64,${imageData}" 
                         style="width:100%; height:auto; max-height:280px; object-fit:contain;" 
                         alt="${title}"
                         class="ai-chart-image"
                         onload="console.log('Chart image loaded: ${title}')"
                         onerror="console.error('Chart image failed: ${title}'); this.style.display='none'; this.parentElement.innerHTML='<p class=\\"text-muted text-center\\">Chart unavailable</p>';">
                    <div class="chart-overlay">
                        <small class="text-muted">
                            <i class="fas fa-robot me-1"></i>AI Generated
                        </small>
                    </div>
                </div>
            `;

            return true;
        } catch (error) {
            console.error(`Error replacing canvas ${canvasId}:`, error);
            return false;
        }
    }

    /**
     * Create demand forecast chart
     */
    createDemandChart(result, formData) {
        const ctx = document.getElementById('demandChart');
        if (!ctx) return;

        const timeframe = parseInt(formData.timeframe) || 6;
        const months = [];
        const demandData = [];

        for (let i = 0; i < timeframe; i++) {
            const date = new Date();
            date.setMonth(date.getMonth() + i);
            months.push(date.toLocaleDateString('en-US', { month: 'short' }));
            
            const growthFactor = 1 + (result.market_growth / 100) * (i / 12);
            const seasonalFactor = 1 + 0.1 * Math.sin((i + new Date().getMonth()) * Math.PI / 6);
            const trendDemand = Math.round(result.predicted_demand * growthFactor * seasonalFactor);
            demandData.push(trendDemand);
        }

        new Chart(ctx, {
            type: 'line',
            data: {
                labels: months,
                datasets: [{
                    label: 'Predicted Demand',
                    data: demandData,
                    borderColor: '#3b82f6',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    fill: true,
                    tension: 0.4,
                    pointRadius: 6,
                    pointHoverRadius: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: true, position: 'top' },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return context.dataset.label + ': ' + context.parsed.y.toLocaleString() + ' units';
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return value.toLocaleString();
                            }
                        }
                    }
                }
            }
        });
    }

    /**
     * Create metrics chart
     */
    createMetricsChart(result) {
        const ctx = document.getElementById('metricsChart');
        if (!ctx) return;

        const marketIntel = result.market_intelligence || {};

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['Market Size (K)', 'Market Share (%)', 'Growth Rate (%)', 'Risk Score', 'Efficiency (%)'],
                datasets: [{
                    label: 'Market Metrics',
                    data: [
                        Math.round((marketIntel.market_size || result.predicted_demand * 10) / 1000),
                        marketIntel.market_share || 25,
                        marketIntel.growth_potential || result.market_growth,
                        marketIntel.risk_score || 30,
                        marketIntel.logistics_efficiency || 85
                    ],
                    backgroundColor: [
                        '#10b981', // Market Size - Green
                        '#3b82f6', // Market Share - Blue
                        '#f59e0b', // Growth Rate - Orange
                        '#ef4444', // Risk Score - Red
                        '#8b5cf6'  // Efficiency - Purple
                    ],
                    borderRadius: 8,
                    borderSkipped: false
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const labels = ['K units', '%', '%', '/100', '%'];
                                return context.dataset.label + ': ' + context.parsed.y + labels[context.dataIndex];
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
    }

    /**
     * Create market share chart
     */
    createShareChart(result) {
        const ctx = document.getElementById('shareChart');
        if (!ctx) return;

        const marketIntel = result.market_intelligence || {};
        const yourShare = marketIntel.market_share || 25;
        const competitorShares = [
            Math.max(15, 40 - yourShare * 0.5),
            Math.max(10, 30 - yourShare * 0.3),
            Math.max(5, 100 - yourShare - (40 - yourShare * 0.5) - (30 - yourShare * 0.3))
        ];

        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Your Product', 'Market Leader', 'Competitor A', 'Others'],
                datasets: [{
                    data: [yourShare, ...competitorShares],
                    backgroundColor: [
                        '#10b981', // Your Product - Green
                        '#ef4444', // Market Leader - Red
                        '#f59e0b', // Competitor A - Orange
                        '#6b7280'  // Others - Gray
                    ],
                    borderWidth: 3,
                    borderColor: '#ffffff',
                    hoverBorderWidth: 5
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            padding: 20,
                            usePointStyle: true
                        }
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return context.label + ': ' + context.parsed + '%';
                            }
                        }
                    }
                },
                cutout: '60%'
            }
        });
    }

    /**
     * Create risk vs opportunity chart
     */
    createRiskChart(result) {
        const ctx = document.getElementById('riskChart');
        if (!ctx) return;

        const marketIntel = result.market_intelligence || {};
        const riskScore = marketIntel.risk_score || 30;
        const opportunityScore = Math.min(100, (result.predicted_demand / 50) + (result.confidence * 30));

        new Chart(ctx, {
            type: 'scatter',
            data: {
                datasets: [{
                    label: 'Market Position',
                    data: [{
                        x: riskScore,
                        y: opportunityScore
                    }],
                    backgroundColor: riskScore < 40 ? '#10b981' : riskScore < 70 ? '#f59e0b' : '#ef4444',
                    borderColor: '#ffffff',
                    borderWidth: 3,
                    pointRadius: 12,
                    pointHoverRadius: 15
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return `Risk: ${context.parsed.x}%, Opportunity: ${context.parsed.y}%`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        title: {
                            display: true,
                            text: 'Risk Level (%)'
                        },
                        min: 0,
                        max: 100
                    },
                    y: {
                        title: {
                            display: true,
                            text: 'Opportunity Score (%)'
                        },
                        min: 0,
                        max: 100
                    }
                }
            }
        });
    }

    /**
     * Wait for DOM elements to be available
     */
    async waitForElements(elementIds, timeout = 5000) {
        const startTime = Date.now();
        
        while (Date.now() - startTime < timeout) {
            const allFound = elementIds.every(id => document.getElementById(id) !== null);
            if (allFound) {
                return true;
            }
            await new Promise(resolve => setTimeout(resolve, 100));
        }
        
        console.warn('Timeout waiting for elements:', elementIds);
        return false;
    }

    /**
     * Retry chart creation
     */
    async retryCharts() {
        if (this.retryCount >= this.maxRetries) {
            console.log('Max retries reached');
            return;
        }

        this.retryCount++;
        console.log(`🔄 Retrying charts (attempt ${this.retryCount}/${this.maxRetries})`);

        // Get the last result from window if available
        if (window.lastPredictionResult && window.lastFormData) {
            await this.ensureChartsDisplay(window.lastPredictionResult, window.lastFormData);
        }
    }

    /**
     * Force display charts with any available data
     */
    forceDisplayCharts(result, formData) {
        console.log('🚀 Force displaying charts');
        
        // Store for retry
        window.lastPredictionResult = result;
        window.lastFormData = formData;

        // Try all methods in sequence
        setTimeout(() => this.ensureChartsDisplay(result, formData), 100);
        setTimeout(() => this.ensureChartsDisplay(result, formData), 1000);
        setTimeout(() => this.ensureChartsDisplay(result, formData), 2000);
    }

    /**
     * Initialize chart display manager
     */
    init() {
        console.log('Chart Display Manager initialized');
        return this;
    }
}

// Create global instance
window.chartManager = new ChartDisplayManager();

// Export for module use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ChartDisplayManager;
}