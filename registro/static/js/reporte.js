
    // document.addEventListener("DOMContentLoaded", function() {
        
    //     // Recibimos los datos directamente desde Django (views.py)
    //     const fechas = {{ fechas_chart|safe }};
    //     const ingresos = {{ ingresos_chart|safe }};
    //     const labelsGarantias = {{ labels_garantias|safe }};
    //     const datosGarantias = {{ datos_garantias|safe }};

    //     // --- GRÁFICO 1: TENDENCIA DE INGRESOS (LÍNEAS) ---
    //     const canvasLineas = document.getElementById('ingresosChart');
    //     if (canvasLineas) {
    //         const ctxLineas = canvasLineas.getContext('2d');
    //         new Chart(ctxLineas, {
    //             type: 'line',
    //             data: {
    //                 labels: fechas,
    //                 datasets: [{
    //                     label: 'Ingresos Diarios (S/)',
    //                     data: ingresos,
    //                     borderColor: '#3b82f6', // Azul
    //                     backgroundColor: 'rgba(59, 130, 246, 0.2)', // Azul transparente
    //                     borderWidth: 2,
    //                     pointBackgroundColor: '#2563eb',
    //                     fill: true,
    //                     tension: 0.3 // Curvas suaves
    //                 }]
    //             },
    //             options: {
    //                 responsive: true,
    //                 maintainAspectRatio: false,
    //                 scales: {
    //                     y: {
    //                         beginAtZero: true,
    //                         ticks: {
    //                             callback: function(value) {
    //                                 return 'S/ ' + value;
    //                             }
    //                         }
    //                     }
    //                 },
    //                 plugins: {
    //                     legend: { display: false }
    //                 }
    //             }
    //         });
    //     }

    //     // --- GRÁFICO 2: TIPOS DE GARANTÍA (PASTEL) ---
    //     const canvasPastel = document.getElementById('garantiasChart');
    //     if (canvasPastel) {
    //         const ctxPastel = canvasPastel.getContext('2d');
    //         new Chart(ctxPastel, {
    //             type: 'doughnut',
    //             data: {
    //                 labels: labelsGarantias,
    //                 datasets: [{
    //                     data: datosGarantias,
    //                     backgroundColor: ['#22c55e', '#3b82f6', '#f97316', '#8b5cf6'],
    //                     hoverOffset: 4
    //                 }]
    //             },
    //             options: {
    //                 responsive: true,
    //                 maintainAspectRatio: false,
    //                 plugins: {
    //                     legend: { position: 'bottom' }
    //                 }
    //             }
    //         });
    //     }
    // });
