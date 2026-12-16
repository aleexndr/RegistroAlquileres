// Mostrar input segun la opcion de garantia

document.addEventListener('DOMContentLoaded',function () {
    actualizarCamposGarantia()
})

function actualizarCamposGarantia() {
    const select = document.getElementById('tipo_garantia');
    const valor = select.value;

    const campoMonto = document.getElementById('campo_garantia_monto');
    const campoOtros = document.getElementById('campo_garantia_otros');

    const inputMonto = document.getElementById('monto_garantia');
    const inputOtros = document.getElementById('otro_garantia');

    // Ocultar ambos primero
    campoMonto.classList.add('hidden');
    campoOtros.classList.add('hidden');

    //Condición de select
    if (valor === 'garantia') {
        campoMonto.classList.remove('hidden');
        inputOtros.value = '';
    } else if (valor === 'otros') {
        campoOtros.classList.remove('hidden');
        inputMonto.value = '';
    }
}