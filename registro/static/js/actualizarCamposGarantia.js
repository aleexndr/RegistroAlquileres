function actualizarCamposGarantia() {
        const select = document.getElementById('tipo_garantia');
        const valor = select.value;

        const campoMonto = document.getElementById('campo_garantia_monto');
        const inputMonto = document.getElementById('monto_garantia'); // Referencia al input
        
        const campoOtros = document.getElementById('campo_garantia_otros');
        const inputOtros = document.getElementById('otro_garantia'); // Referencia al input

        // 1. Ocultar todo primero
        campoMonto.classList.add('hidden');
        campoOtros.classList.add('hidden');

        // 2. Mostrar según corresponda
        if (valor === 'garantia') {
            campoMonto.classList.remove('hidden');
            inputOtros.value = ''; // Limpiamos el otro input por si acaso
        } else if (valor === 'otros') {
            campoOtros.classList.remove('hidden');
            inputMonto.value = ''; // Limpiamos el monto por si acaso
        } else {
            // Si es "-" o "dni", limpiamos AMBOS valores visualmente
            inputMonto.value = '';
            inputOtros.value = '';
        }
    }