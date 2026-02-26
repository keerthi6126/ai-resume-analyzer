document.addEventListener('DOMContentLoaded', () => {
    // 1. Score Meter (using Chart.js Doughnut)
    const ctxScore = document.getElementById('scoreMeter').getContext('2d');
    const scoreValue = resumeResults.score;
    
    new Chart(ctxScore, {
        type: 'doughnut',
        data: {
            datasets: [{
                data: [scoreValue, 100 - scoreValue],
                backgroundColor: ['#2575fc', '#3a3a4a'],
                borderWidth: 0
            }]
        },
        options: {
            cutout: '80%',
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                tooltip: { enabled: false },
                legend: { display: false }
            }
        }
    });

    // 2. Skill Match Bar Chart
    const ctxSkills = document.getElementById('skillsChart').getContext('2d');
    new Chart(ctxSkills, {
        type: 'bar',
        data: {
            labels: ['Matched Skills', 'Missing Skills'],
            datasets: [{
                label: 'Skill Count',
                data: [resumeResults.matchedCount, resumeResults.missingCount],
                backgroundColor: ['#198754', '#dc3545'],
                borderRadius: 5
            }]
        },
        options: {
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { color: '#a0a0b0' },
                    grid: { color: '#3a3a4a' }
                },
                x: {
                    ticks: { color: '#a0a0b0' },
                    grid: { display: false }
                }
            },
            plugins: {
                legend: { display: false }
            }
        }
    });
});
