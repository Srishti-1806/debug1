// Initiate the chart of new leads data from the API
async function updateCourse(dataMonth) {
    try {
        const csrfToken = getCSRFToken();
        const response = await fetch('/dashboard_course/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken 
            },
            body: JSON.stringify({
                dataMonth: dataMonth,
            })
        });

        let data = await response.json();
        data = data.data;
        const ctxv = document.getElementById('courseChart').getContext('2d');


        // Find max count value for dynamic scaling
        const counts = data.map(item => item.course_count);
        const maxCount = Math.max(...counts);
        const minCount = Math.min(...counts);
        const dynamicMaxHeight = Math.max(10, maxCount + Math.ceil(maxCount * 0.1)); // 10% padding

        // Create gradient
        const gradient = ctxv.createLinearGradient(0, 0, 400, 0);
        gradient.addColorStop(0, "#00005a");
        gradient.addColorStop(1, "#008fe6");

        // Set labels (Countries on Y-axis) and Data (Counts on X-axis)
        const labels = data.map(item => item.standard);
        const datasets = {
            label: "Course Count",
            data: data.map(item => item.course_count),
            backgroundColor: data.map(() => gradient),
            borderWidth: 0,
            
        };

        // Destroy previous chart if it exists
        if (window.chart1) {
            window.chart1.destroy();
        }

        window.chart1 = new Chart(ctxv, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [datasets],
            },
            options: {
                
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    mode: 'index', // Enable tooltip on index hover
                },
                onHover: (event, elements) => {
                    const chart = window.chart1;
                    const xAxis = chart.scales.x;
                    const mouseX = event.native.clientX - chart.canvas.getBoundingClientRect().left;
                    const closestLabelIndex = xAxis.getValueForPixel(mouseX);
            
                    // Show tooltip when hovering over bars or X-axis labels
                    if (elements.length > 0 || (closestLabelIndex >= 0 && closestLabelIndex < chart.data.labels.length)) {
                        chart.tooltip.setActiveElements(
                            [{ datasetIndex: 0, index: closestLabelIndex }],
                            { x: event.x, y: event.y }
                        );
                        chart.update();
                    }
                },
                scales: {
                    y: { 
                        beginAtZero: true,
                    },
                    x: {
                        ticks: {
                            autoSkip: true,
                            padding: 5
                        }
                    }
                },
                layout: {
                    padding: {
                        left: 20,
                        right: 20,
                        top: 10,
                        bottom: 10
                    }
                }
            }
        });

    } catch (error) {
        console.error("Error fetching data:", error);
    }

}
