
async function learnersChart(dataMonth) {
    try {
        
        // Prepare POST request payload
        const payload = {
            dataMonth:dataMonth
        };

        // Fetch data via POST request
        const csrfToken = getCSRFToken();
        const response = await fetch('/dashboard_learners/', {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken 
            },
            body: JSON.stringify(payload)
        });

        const result = await response.json();
        const business = result.data;
        const labels = business.map(item => item.standard);
        const dataPoints = business.map(item => item.course_count);


        const ctx = document.getElementById("learnerChart").getContext("2d");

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
                    label: 'Learners Count',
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
    }
}







[
    {
      "dataLabel": "ISO 9001:2015 QMS",
      "count": 661
    },
    {
      "dataLabel": "ISO 45001:2018 OHSMS",
      "count": 420
    },
    {
      "dataLabel": "ISO 22301:2019 BCMS",
      "count": 35
    },
    //FF
    {
      "dataLabel": "ISO 27001:2022 ISMS",
      "count": 92
    },
    //FF
    {
      "dataLabel": "ISO 14001:2015 EMS",
      "count": 231
    },
    {
      "dataLabel": "HACCP",
      "count": 11
    },
    {
      "dataLabel": "ISO 13485:2016 MDQMS",
      "count": 115
    },
    {
      "dataLabel": "ISO 22000:2018 FSMS",
      "count": 98
    },
    {
      "dataLabel": "Core Tools",
      "count": 1
    },
    {
      "dataLabel": "ISO 50001:2018 EnMS",
      "count": 13
    },
    {
      "dataLabel": "ISO/IEC 17025:2017 LMS",
      "count": 5
    },
    {
      "dataLabel": "ISO 37001:2016 Anti-bribery Management Systems",
      "count": 3
    },
    {
      "dataLabel": "ISO 41001:2018 (FMS)",
      "count": 4
    },
    {
      "dataLabel": "ISO 42001:2023 AIMS",
      "count": 31
    },
    // FF
    {
      "dataLabel": "ISO 45001:2018 (OHSMS)",
      "count": 10
    },
    {
      "dataLabel": "ISO 39001:2012 RTSMS",
      "count": 2
    },
    {
      "dataLabel": "ISO 14001:2015 (EMS)",
      "count": 6
    },
    //FF
    {
      "dataLabel": "ISO/IEC 27001:2022 ISMS",
      "count": 39
    },
    {
      "dataLabel": "ISO 29001:2020 OGQMS",
      "count": 2
    },
    {
      "dataLabel": null,
      "count": 29
    },
    {
      "dataLabel": "Certificate",
      "count": 1
    },
    
    
    
  ]
