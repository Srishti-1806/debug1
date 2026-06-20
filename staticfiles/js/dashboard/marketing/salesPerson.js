document.querySelectorAll('.salesDateBtns .newDateBtn').forEach(btn => {
    btn.addEventListener('click', function() {
        this.closest('.salesDateBtns').querySelector('.BtnActive')?.classList.remove('BtnActive');
        this.classList.add('BtnActive');
    });
});

document.querySelectorAll('.salesStatusBtns .newStatusBtn').forEach(btn => {
    btn.addEventListener('click', function() {
        this.closest('.salesStatusBtns').querySelector('.BtnActive')?.classList.remove('BtnActive');
        this.classList.add('BtnActive');
    });
});

async function salesChart(dataDuration, dataStatus) {
    try {
        if (dataDuration == '') {
            const activeBtn = document.querySelector('.salesDateBtns .BtnActive');
            dataDuration = activeBtn ? activeBtn.getAttribute('data-value') : null;
        }

        if (dataStatus == '') {
            const activeBtn = document.querySelector('.salesStatusBtns .BtnActive');
            dataStatus = activeBtn ? activeBtn.getAttribute('data-value') : null;
        }

        const payload = {
            dataType: "assignLead",
            dataDuration: dataDuration,
            dataStatus: dataStatus
        };

        const csrfToken = getCSRFToken();
        const response = await fetch('/getSalesPersonData/', {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken 
            },
            body: JSON.stringify(payload)
        });

        const result = await response.json();
        const salesPerson = result.data.leads_array;
        const sales_count = result.data.assigned_leads_total;
        const sales_count_itself = result.data.assigned_leads_itself;
        const data_user_type = result.data.user_type;
        const user_type_new = result.data.user_type_data;
        if(user_type_new == "Top Management")
        {
            document.getElementById("assigned_it_self").style="display:none";
        }
        document.getElementById("assign_by_itself_count").innerText = sales_count_itself;
        document.getElementById("user_type_text").innerHTML = `${data_user_type} <span id="all_sales_count">${sales_count}</span>`;
        function getBlueShades(count) {
            const shades = ["#8cd147", "#48d1cc", "#478cd1", "#d14747", "#454545", "#f2000d", "#fffc60", "#818800", "#6e5959"];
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

        const labels2 = salesPerson.map(item => item.dataLabel);

        const ctx2 = document.getElementById("chart-line").getContext("2d");
        if (window.chartdoughnut) {
            window.chartdoughnut.destroy();
        }

        window.chartdoughnut = new Chart(ctx2, {
            type: 'bar',
            data: {
                labels: labels2,
                datasets: [{
                    label: 'Sales',
                    data: datasets2.data,
                    backgroundColor: '#008fe6',
                    borderColor: '#388E3C',
                    borderWidth: 1
                }]
            },
            options: {
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false  // optional, hide legend
                    },
                    tooltip: {
                        callbacks: {
                            label: function(tooltipItem) {
                                const value = tooltipItem.raw;
                                return `${tooltipItem.label}: ${value}`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        beginAtZero: true,
                        ticks: {
                            color: 'black',
                            font: {
                                size: 13,
                                family: "Arial",
                                weight: 'bold'
                            }
                        }
                    },
                    y: {
                        ticks: {
                            color: 'black',
                            font: {
                                size: 13,
                                family: "Arial",
                                weight: 'bold'
                            }
                        }
                    }
                },
                onClick: (event, elements) => {
                    if (elements.length > 0) {
                        const index = elements[0].index;
                        const selectedPerson = salesPerson[index];
                        openModal(selectedPerson, 'salesPerson');
                    }
                }
            }
        });

    } catch (error) {
        console.error("Error fetching data:", error);
    } finally {
        document.getElementById('loader').innerHTML = '';
    }
}
