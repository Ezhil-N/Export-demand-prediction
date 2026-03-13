// Market Charts JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Chart.js default configuration
    Chart.defaults.font.family = 'Inter, sans-serif';
    Chart.defaults.color = '#64748b';
    
    // Main Chart
    const mainCtx = document.getElementById('mainChart').getContext('2d');
    const mainChart = new Chart(mainCtx, {
        type: 'line',
        data: {
            labels: ['9:00', '10:00', '11:00', '12:00', '13:00', '14:00', '15:00', '16:00'],
            datasets: [{
                label: 'Portfolio Value',
                data: [2800, 2820, 2790, 2850, 2830, 2870, 2847, 2860],
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: '#3b82f6',
                pointBorderColor: '#ffffff',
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
                    display: false
                }
            },
            scales: {
                x: {
                    grid: {
                        color: 'rgba(226, 232, 240, 0.5)',
                        borderColor: 'rgba(226, 232, 240, 0.8)'
                    },
                    ticks: {
                        color: '#64748b'
                    }
                },
                y: {
                    grid: {
                        color: 'rgba(226, 232, 240, 0.5)',
                        borderColor: 'rgba(226, 232, 240, 0.8)'
                    },
                    ticks: {
                        color: '#64748b',
                        callback: function(value) {
                            return '$' + value.toLocaleString();
                        }
                    }
                }
            },
            elements: {
                point: {
                    hoverBackgroundColor: '#3b82f6'
                }
            }
        }
    });

    // Volume Chart
    const volumeCtx = document.getElementById('volumeChart').getContext('2d');
    const volumeChart = new Chart(volumeCtx, {
        type: 'bar',
        data: {
            labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
            datasets: [{
                label: 'Volume',
                data: [45.2, 38.7, 52.1, 41.8, 48.3],
                backgroundColor: [
                    'rgba(59, 130, 246, 0.8)',
                    'rgba(139, 92, 246, 0.8)',
                    'rgba(6, 182, 212, 0.8)',
                    'rgba(16, 185, 129, 0.8)',
                    'rgba(245, 158, 11, 0.8)'
                ],
                borderColor: [
                    '#3b82f6',
                    '#8b5cf6',
                    '#06b6d4',
                    '#10b981',
                    '#f59e0b'
                ],
                borderWidth: 2,
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    grid: {
                        display: false
                    },
                    ticks: {
                        color: '#64748b'
                    }
                },
                y: {
                    grid: {
                        color: 'rgba(226, 232, 240, 0.5)'
                    },
                    ticks: {
                        color: '#64748b',
                        callback: function(value) {
                            return value + 'M';
                        }
                    }
                }
            }
        }
    });

    // Distribution Chart (Doughnut)
    const distributionCtx = document.getElementById('distributionChart').getContext('2d');
    const distributionChart = new Chart(distributionCtx, {
        type: 'doughnut',
        data: {
            labels: ['Tech', 'Finance', 'Healthcare', 'Energy', 'Others'],
            datasets: [{
                data: [35, 25, 20, 12, 8],
                backgroundColor: [
                    '#3b82f6',
                    '#8b5cf6',
                    '#06b6d4',
                    '#10b981',
                    '#f59e0b'
                ],
                borderColor: '#ffffff',
                borderWidth: 3,
                hoverOffset: 10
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
                        usePointStyle: true,
                        color: '#64748b'
                    }
                }
            },
            cutout: '60%'
        }
    });

    // Time filter functionality
    const timeButtons = document.querySelectorAll('.time-btn');
    timeButtons.forEach(button => {
        button.addEventListener('click', function() {
            timeButtons.forEach(btn => btn.classList.remove('active'));
            this.classList.add('active');
            
            // Update chart data based on selected timeframe
            updateChartData(this.textContent);
        });
    });

    function updateChartData(timeframe) {
        let newData, newLabels;
        
        switch(timeframe) {
            case '1D':
                newLabels = ['9:00', '10:00', '11:00', '12:00', '13:00', '14:00', '15:00', '16:00'];
                newData = [2800, 2820, 2790, 2850, 2830, 2870, 2847, 2860];
                break;
            case '1W':
                newLabels = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'];
                newData = [2750, 2780, 2820, 2800, 2847];
                break;
            case '1M':
                newLabels = ['Week 1', 'Week 2', 'Week 3', 'Week 4'];
                newData = [2650, 2720, 2780, 2847];
                break;
            case '3M':
                newLabels = ['Month 1', 'Month 2', 'Month 3'];
                newData = [2500, 2680, 2847];
                break;
            case '1Y':
                newLabels = ['Q1', 'Q2', 'Q3', 'Q4'];
                newData = [2200, 2450, 2650, 2847];
                break;
        }
        
        mainChart.data.labels = newLabels;
        mainChart.data.datasets[0].data = newData;
        mainChart.update('active');
    }

    // Add smooth animations
    function animateValue(element, start, end, duration) {
        let startTimestamp = null;
        const step = (timestamp) => {
            if (!startTimestamp) startTimestamp = timestamp;
            const progress = Math.min((timestamp - startTimestamp) / duration, 1);
            const current = Math.floor(progress * (end - start) + start);
            element.textContent = '$' + current.toLocaleString();
            if (progress < 1) {
                window.requestAnimationFrame(step);
            }
        };
        window.requestAnimationFrame(step);
    }

    // Animate market values on load
    const marketValues = document.querySelectorAll('.market-value');
    marketValues.forEach((element, index) => {
        const finalValue = parseInt(element.textContent.replace(/[$,]/g, ''));
        element.textContent = '$0';
        setTimeout(() => {
            animateValue(element, 0, finalValue, 1500);
        }, index * 200);
    });
});