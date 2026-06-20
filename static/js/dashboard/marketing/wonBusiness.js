document.querySelectorAll('.businessDateBtns .newDateBtn').forEach(btn => {
    btn.addEventListener('click', function() {
        this.closest('.businessDateBtns').querySelector('.BtnActive')?.classList.remove('BtnActive');
        this.classList.add('BtnActive');
    });
});

document.querySelectorAll('.businessStatusBtns .newStatusBtn').forEach(btn => {
    btn.addEventListener('click', function() {
        this.closest('.businessStatusBtns').querySelector('.BtnActive')?.classList.remove('BtnActive');
        this.classList.add('BtnActive');
    });
});

document.querySelectorAll('.businessPersonBtns .newPersonBtn').forEach(btn => {
    btn.addEventListener('click', function() {
        this.closest('.businessPersonBtns').querySelector('.BtnActive')?.classList.remove('BtnActive');
        this.classList.add('BtnActive');
    });
});

async function businessChart(dataDuration, dataStatus, personID,country) {
    try {
        if (dataDuration == '') {
            const activeBtn = document.querySelector('.businessDateBtns .BtnActive');
            dataDuration = activeBtn ? activeBtn.getAttribute('data-value') : null;
        }
    
        if (dataStatus == '') {
            const activeBtn = document.querySelector('.businessStatusBtns .BtnActive');
            dataStatus = activeBtn ? activeBtn.getAttribute('data-value') : null;
        }
        if (personID == '') {
            const activeBtn = document.querySelector('.businessPersonBtns .BtnActive');
            personID = activeBtn ? activeBtn.getAttribute('data-value') : null;
        }
        // Prepare POST request payload
        const payload = {
            personID: personID,
            dataDuration: dataDuration,
            dataStatus: dataStatus,
            country:country
        };

        // Fetch data via POST request
        const csrfToken = getCSRFToken();
        const response = await fetch('/getBusinessData/', {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken 
            },
            body: JSON.stringify(payload)
        });

        const result = await response.json();
        const business = result.data.currency_totals;
        const labels = business.map(item => item.dataLabel);
        const dataPoints = business.map(item => item.total);


        const ctx = document.getElementById("linegraph").getContext("2d");

        // Create gradient effect for a 3D-like look
        let gradient = ctx.createLinearGradient(0, 0, 0, 400);
        gradient.addColorStop(0, 'rgba(0, 123, 255, 0.6)'); // Lighter blue at the top
        gradient.addColorStop(1, 'rgba(0, 123, 255, 0.1)'); // Transparent at the bottom
        if (window.chartLine) {
            window.chartLine.destroy();
        }
        // Render 3D-like Line Chart
        window.chartLine = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Sales Count',
                    data: dataPoints,
                    backgroundColor: gradient,
                    borderColor: '#007bff',
                    borderWidth: 2,
                    pointBackgroundColor: '#ffffff',
                    pointBorderColor: '#007bff',
                    pointRadius: 6, 
                    pointHoverRadius: 8, 
                    tension: 0.4, // Smooth curve effect
                    fill: true, // Apply gradient fill
                    shadowOffsetX: 4, // Adds slight shadow effect
                    shadowOffsetY: 4,
                    shadowBlur: 6,
                    shadowColor: 'rgba(0,0,0,0.3)'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: true,
                        position: 'top',
                        labels: {
                            color: 'black',
                            font: {
                                size: 14,
                                family: "Arial",
                                weight: 'bold'
                            }
                        }
                    },
                    tooltip: {
                        callbacks: {
                            label: function(tooltipItem) {
                                return `${tooltipItem.label}: ${tooltipItem.raw}`;
                            }
                        }
                    }
                },
                onClick: (event, elements) => {
                    if (elements.length > 0) {
                        const index = elements[0].index;
                        const selectedbusiness = business[index];
                        openModal(selectedbusiness,'currency'); 
                    }
                },
                scales: {
                    x: {
                        grid: {
                            color: 'rgba(0, 0, 0, 0.1)',
                            borderDash: [5, 5] // Dashed grid lines
                        },
                        ticks: {
                            color: '#333',
                            font: {
                                size: 12,
                                weight: 'bold'
                            }
                        }
                    },
                    y: {
                        grid: {
                            color: 'rgba(0, 0, 0, 0.1)',
                            borderDash: [5, 5]
                        },
                        ticks: {
                            color: '#333',
                            font: {
                                size: 12,
                                weight: 'bold'
                            }
                        }
                    }
                }
            }
        });

    } catch (error) {
        console.error("Error fetching data:", error);
    } finally {
        // Hide loader
        document.getElementById('loader').innerHTML = '';
    }
}
