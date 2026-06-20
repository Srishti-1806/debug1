async function resultStandardChart(dataMonth) {
    try {
        const payload = { dataMonth: dataMonth };

        const csrfToken = getCSRFToken();
        const response = await fetch('/dashboard_resultMonthStandard/', {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken 
            },
            body: JSON.stringify(payload)
        });

        const result = await response.json();
        const business = result.data;
        console.log(business);

        const ctx = document.getElementById("resultStandardChart").getContext("2d");

        // If no data is received, display "No Data Available" message
        if (!business || business.length === 0) {
            if (window.chartLine1) {
                window.chartLine1.destroy();
            }

            const noDataPlugin = {
                id: 'noDataPlugin',
                afterDraw(chart) {
                    const { width, height, ctx } = chart;
                    const text = "No Data Available";

                    ctx.save();
                    ctx.font = "bold 24px Arial";
                    ctx.fillStyle = "black";
                    ctx.textAlign = "center";
                    ctx.textBaseline = "middle";
                    ctx.fillText(text, width / 2, height / 2);
                    ctx.restore();
                }
            };

            window.chartLine1 = new Chart(ctx, {
                type: 'line',
                data: { labels: [], datasets: [] },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: { x: { display: false }, y: { display: false } },
                    plugins: { legend: { display: false } }
                },
                plugins: [noDataPlugin]
            });

            return;
        }

        // Extract labels and data
        const labels = business.map(item => item.standard);
        const passData = business.map(item => item.pass_count);
        const failData = business.map(item => item.fail_count);

        // Blue shades for Pass and Fail lines
        let passGradient = ctx.createLinearGradient(0, 0, 0, 400);
        passGradient.addColorStop(0, 'rgba(0, 76, 153, 0.6)'); // Darker blue
        passGradient.addColorStop(1, 'rgba(0, 76, 153, 0.1)');

        let failGradient = ctx.createLinearGradient(0, 0, 0, 400);
        failGradient.addColorStop(0, 'rgba(102, 178, 255, 0.6)'); // Lighter blue
        failGradient.addColorStop(1, 'rgba(102, 178, 255, 0.1)');

        if (window.chartLine1) {
            window.chartLine1.destroy();
        }

        // Render Line Chart
        window.chartLine1 = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Pass',
                        data: passData,
                        backgroundColor: passGradient,
                        borderColor: '#004c99', // Darker blue border
                        borderWidth: 2,
                        pointBackgroundColor: '#ffffff',
                        pointBorderColor: '#004c99',
                        pointRadius: 6,
                        pointHoverRadius: 8,
                        tension: 0.4,
                        fill: true
                    },
                    {
                        label: 'Fail',
                        data: failData,
                        backgroundColor: failGradient,
                        borderColor: '#66b2ff', // Lighter blue border
                        borderWidth: 2,
                        pointBackgroundColor: '#ffffff',
                        pointBorderColor: '#66b2ff',
                        pointRadius: 6,
                        pointHoverRadius: 8,
                        tension: 0.4,
                        fill: true
                    }
                ]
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
                            font: { size: 14, family: "Arial", weight: 'bold' }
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
                        grid: { color: 'rgba(0, 0, 0, 0.1)', borderDash: [5, 5] },
                        ticks: { color: '#333', font: { size: 12, weight: 'bold' } }
                    },
                    y: {
                        grid: { color: 'rgba(0, 0, 0, 0.1)', borderDash: [5, 5] },
                        ticks: { color: '#333', font: { size: 12, weight: 'bold' } }
                    }
                }
            }
        });

    } catch (error) {
        console.error("Error fetching data:", error);
    }
}
