document.addEventListener("click", function(e) {
        if (e.target.closest(".eliminarBtn")) {
            e.target.closest(".disfraz-item, .bg-blue-600").remove();
        }
    });


document.addEventListener('DOMContentLoaded', function () {
    const precioInput = document.getElementById('total');
    const aCuentaInput = document.getElementById('a_cuenta');
    const restaInput = document.getElementById('resta');

    function actualizarResta() {
        const precio = parseFloat(precioInput.value) || 0;
        const aCuenta = parseFloat(aCuentaInput.value) || 0;
        
        if (!isNaN(precio) && !isNaN(aCuenta)) {
            let resta = precio - aCuenta;
            restaInput.value = resta.toFixed(2);
        } else {
            restaInput.value = '';
        }
    }

    precioInput.addEventListener('input', actualizarResta);
    aCuentaInput.addEventListener('input', actualizarResta);
});


