async function resultMonth(dataMonth) {
    try {
        const payload = {
            dataMonth: dataMonth
        };

        const csrfToken = getCSRFToken();
        const response = await fetch('/dashboard_resultMonth/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify(payload)
        });

        const result = await response.json();
        const salesPerson = result.data;


        // Check if data is empty
        if (salesPerson.length === 0) {
            const opResultMonth = document.getElementById("resultChart").getContext("2d");
            if (window.chartdoughnut) {
                window.chartdoughnut.destroy();
            }

            // Custom Plugin to Show "No Data" in Center
            const centerText = {
                id: 'centerTextPlugin',
                afterDraw(chart2) {
                    const { width, height, ctx } = chart2;
                    const text = 'No Data'; // Set the message for empty data

                    ctx.save();
                    ctx.font = `bold 24px Arial`; // Bold and larger font
                    ctx.fillStyle = 'black';
                    ctx.textAlign = 'center';
                    ctx.textBaseline = 'middle';

                    ctx.fillText(text, width / 2, height / 2); // Center text inside donut
                    ctx.restore();
                }
            };

            window.chartdoughnut = new Chart(opResultMonth, {
                type: 'doughnut',
                data: {
                    labels: [],
                    datasets: [{
                        label: 'No Data',
                        data: [],
                        backgroundColor: '#cccccc', // Gray color to indicate no data
                        borderColor: '#ffffff',
                        borderWidth: 2,
                        hoverOffset: 8
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    cutout: '45%',
                    plugins: {
                        legend: {
                            display: false // Hide legend when there's no data
                        },
                        tooltip: {
                            enabled: false // Disable tooltip when there's no data
                        }
                    }
                },
                plugins: [centerText]
            });

            return; // Exit early since there's no data to plot
        }

        // Function to get blue shades for the chart
        function getBlueShades(count) {
            const shades = ["#001f3f", "#003366", "#004c99", "#0066cc", "#0080ff", "#3399ff", "#66b2ff", "#99ccff", "#cce6ff"];
            return Array.from({ length: count }, (_, i) => shades[i % shades.length]);
        }

        const backgroundColors = getBlueShades(salesPerson.length);

        const datasets2 = {
            label: 'Count',
            data: salesPerson.map(item => item.count),
            backgroundColor: backgroundColors,
            borderColor: '#ffffff',
            borderWidth: 2,
            hoverOffset: 8
        };

        const labels2 = salesPerson.map(item => item.status);

        const opResultMonth = document.getElementById("resultChart").getContext("2d");
        if (window.chartdoughnut) {
            window.chartdoughnut.destroy();
        }

        // Custom Plugin to Show Count in Center
        const centerText = {
            id: 'centerTextPlugin',
            afterDraw(chart2) {
                const { width, height, ctx } = chart2;
                const text = chart2.hoveredValue || '';

                ctx.save();
                ctx.font = `bold 24px Arial`; // Bold and larger font
                ctx.fillStyle = 'black';
                ctx.textAlign = 'center';
                ctx.textBaseline = 'middle';

                ctx.fillText(text, width / 2, height / 2); // Center text inside donut
                ctx.restore();
            }
        };

        window.chartdoughnut = new Chart(opResultMonth, {
            type: 'doughnut',
            data: {
                labels: labels2,
                datasets: [datasets2]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: '45%',
                plugins: {
                    legend: {
                        display: true,
                        position: 'bottom',
                        labels: {
                            color: 'black',
                            font: {
                                size: 13,
                                family: "Arial",
                                weight: 'bold',
                                lineHeight: 2
                            }
                        }
                    },
                    tooltip: {
                        callbacks: {
                            label: function(tooltipItem) {
                                let value = tooltipItem.raw;
                                return `${tooltipItem.label}: ${value}`;
                            }
                        }
                    }
                },
                onHover: (event, elements) => {
                    if (elements.length) {
                        const index = elements[0].index;
                        window.chartdoughnut.hoveredValue = datasets2.data[index];
                    } else {
                        window.chartdoughnut.hoveredValue = '';
                    }
                    window.chartdoughnut.update();
                }
            },
            plugins: [centerText]
        });

    } catch (error) {
        console.error("Error fetching data:", error);
    }
}
