document.querySelectorAll('.newLeadDateBtns .newDateBtn').forEach(btn => {
    btn.addEventListener('click', function() {
        this.closest('.newLeadDateBtns').querySelector('.BtnActive')?.classList.remove('BtnActive');
        this.classList.add('BtnActive');
    });
});

document.querySelectorAll('.newLeadBtns .newtypeBtn').forEach(btn => {
    btn.addEventListener('click', function() {
        this.closest('.newLeadBtns').querySelector('.BtnActive')?.classList.remove('BtnActive');
        this.classList.add('BtnActive');
    });
});
document.querySelectorAll('.newLeadStatusBtns .newStatusBtn').forEach(btn => {
    btn.addEventListener('click', function() {
        this.closest('.newLeadStatusBtns').querySelector('.BtnActive')?.classList.remove('BtnActive');
        this.classList.add('BtnActive');
    });
});


// Initiate the chart of new leads data from the API
async function updateChart(dataType, dataDuration,dataStatus) {
    document.getElementById('loader').innerHTML = `<img src="/static/img/loading-gif.gif" style="height:25px;">`;
    if (dataType == '') {
        const activeBtn = document.querySelector('.newLeadBtns .BtnActive');
        dataType = activeBtn ? activeBtn.getAttribute('data-value') : null;
    }

    if (dataDuration == '') {
        const activeBtn = document.querySelector('.newLeadDateBtns .BtnActive');
        dataDuration = activeBtn ? activeBtn.getAttribute('data-value') : null;
    }

    if (dataStatus == '') {
        const activeBtn = document.querySelector('.newLeadDateBtns .BtnActive');
        dataStatus = activeBtn ? activeBtn.getAttribute('data-value') : null;
    }
    try {
        const csrfToken = getCSRFToken();
        const response = await fetch('/dashboard_newLead/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken 
            },
            body: JSON.stringify({
                dataType: dataType,
                dataDuration: dataDuration,
                dataStatus: dataStatus
            })
        });

        let data = await response.json();
        data = data.data;

        const mrNewLead = document.getElementById('leadCountChart').getContext('2d');


        // Find max count value for dynamic scaling
        const counts = data.leads_array.map(item => item.count);
        const maxCount = Math.max(...counts);
        const minCount = Math.min(...counts);
        const dynamicMaxHeight = Math.max(10, maxCount + Math.ceil(maxCount * 0.1)); // 10% padding

        // Create gradient
        const gradient = mrNewLead.createLinearGradient(0, 0, 400, 0);
        gradient.addColorStop(0, "#00005a");
        gradient.addColorStop(1, "#008fe6");

        // Set labels (Countries on Y-axis) and Data (Counts on X-axis)
        const labels = data.leads_array.map(item => item.dataLabel);
        const datasets = {
            label: "Lead Count",
            data: data.leads_array.map(item => item.count),
            backgroundColor: data.leads_array.map(() => gradient),
            borderWidth: 0,
            
        };

        // Destroy previous chart if it exists
        if (window.chart1) {
            window.chart1.destroy();
        }

        window.chart1 = new Chart(mrNewLead, {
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
                
                    const mouseX = event.native?.clientX ?? 0;
                    const canvasLeft = chart.canvas.getBoundingClientRect().left;
                    const mousePos = mouseX - canvasLeft;
                
                    const closestLabelIndex = Math.round(xAxis.getValueForPixel(mousePos));
                
                    // Safe bounds check
                    if (
                        !isNaN(closestLabelIndex) &&
                        closestLabelIndex >= 0 &&
                        closestLabelIndex < chart.data.labels.length
                    ) {
                        chart.tooltip.setActiveElements(
                            [{ datasetIndex: 0, index: closestLabelIndex }],
                            { x: event.x, y: event.y }
                        );
                        chart.update();
                    }
                },                
                onClick: (event, elements) => {
                    if (elements.length > 0) {
                        const index = elements[0].index;
                        const selectedData = data.leads_array[index];
                        openModal(selectedData, 'newLead'); 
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

    document.getElementById('loader').innerHTML = '';
}
