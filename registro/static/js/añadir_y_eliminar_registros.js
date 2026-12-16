document.addEventListener("DOMContentLoaded", function() {
    
    // --- REFERENCIAS AL DOM ---
    const addBtn = document.getElementById("addDisfrazBtn");
    const container = document.getElementById("disfracesContainer");
    const template = document.getElementById("disfrazTemplate");
    
    const totalInput = document.getElementById("total");
    const aCuentaInput = document.getElementById("a_cuenta");
    const restaInput = document.getElementById("resta");

    const hoy = new Date().toISOString().split("T")[0];

    // --- FUNCIÓN PRINCIPAL DE CÁLCULO ---
    function calcularTotal() {
        let totalGeneral = 0;

        // 1. Buscamos todas las tarjetas de disfraces (las que tienen la clase de animación)
        // Nota: Si cambiaste la clase de animación, asegúrate de que esto coincida.
        // Usamos querySelectorAll sobre el container para encontrar los hijos directos.
        const tarjetas = container.querySelectorAll(".animate-fade-in-up");

        tarjetas.forEach(tarjeta => {
            // Dentro de cada tarjeta, buscamos SUS inputs específicos
            const inputCant = tarjeta.querySelector('input[name="cantidad[]"]');
            const inputPrecio = tarjeta.querySelector('input[name="precio[]"]');

            // Obtenemos valores (o 0 si están vacíos)
            const cantidad = parseFloat(inputCant.value) || 0;
            const precioUnit = parseFloat(inputPrecio.value) || 0;

            // Lógica: Multiplicamos Cantidad * Precio Unitario
            const subtotal = cantidad * precioUnit;
            
            totalGeneral += subtotal;
        });

        // 2. Actualizamos el input TOTAL
        totalInput.value = totalGeneral.toFixed(2);

        // 3. Actualizamos la RESTA (Total - A Cuenta)
        const aCuenta = parseFloat(aCuentaInput.value) || 0;
        const resta = totalGeneral - aCuenta;
        restaInput.value = resta.toFixed(2);
    }

    // --- AGREGAR NUEVO DISFRAZ ---
    if (addBtn) {
        addBtn.addEventListener("click", () => {
            const clone = template.content.cloneNode(true);
            
            // Configurar valores por defecto
            const fechaEntrega = clone.querySelector("input[name='fecha_entrega[]']");
            if (fechaEntrega) fechaEntrega.value = hoy;

            const cantidadInput = clone.querySelector("input[name='cantidad[]']");
            if (cantidadInput) cantidadInput.value = 1;

            // --- EVENTOS PARA EL NUEVO DISFRAZ ---
            
            // 1. Eliminar
            const btnEliminar = clone.querySelector(".eliminarBtn");
            btnEliminar.addEventListener("click", (e) => {
                const tarjeta = e.target.closest(".animate-fade-in-up");
                if (tarjeta) {
                    tarjeta.remove();
                    calcularTotal(); // Recalcular al borrar
                }
            });

            // 2. Recalcular al cambiar PRECIO
            const inputPrecio = clone.querySelector('input[name="precio[]"]');
            inputPrecio.addEventListener("input", calcularTotal);

            // 3. Recalcular al cambiar CANTIDAD (¡ESTO FALTABA!)
            if (cantidadInput) {
                cantidadInput.addEventListener("input", calcularTotal);
            }

            container.appendChild(clone);
            
            // Calculamos una vez por si acaso (aunque estará en 0)
            calcularTotal();
        });
    }

    // --- EVENTOS GLOBALES ---
    // Si cambian el monto "A cuenta", recalculamos la resta
    if (aCuentaInput) {
        aCuentaInput.addEventListener("input", calcularTotal);
    }
    
    // Si editas manualmente el total (opcional, pero por seguridad)
    if (totalInput) {
        totalInput.addEventListener("input", () => {
             const total = parseFloat(totalInput.value) || 0;
             const aCuenta = parseFloat(aCuentaInput.value) || 0;
             restaInput.value = (total - aCuenta).toFixed(2);
        });
    }

    // --- PARA MODO EDICIÓN ---
    // Si la página carga con disfraces ya existentes (modo editar),
    // necesitamos asignarles los eventos también.
    const tarjetasExistentes = container.querySelectorAll(".animate-fade-in-up");
    tarjetasExistentes.forEach(tarjeta => {
        const inputP = tarjeta.querySelector('input[name="precio[]"]');
        const inputC = tarjeta.querySelector('input[name="cantidad[]"]');
        const btnDel = tarjeta.querySelector(".eliminarBtnExistente") || tarjeta.querySelector(".eliminarBtn");

        if (inputP) inputP.addEventListener("input", calcularTotal);
        if (inputC) inputC.addEventListener("input", calcularTotal);
        
        if (btnDel) {
            btnDel.addEventListener("click", (e) => {
                // Lógica de eliminación para existentes (si no usas el otro script específico)
                 const card = e.target.closest(".animate-fade-in-up");
                 if(card) {
                     card.remove();
                     calcularTotal();
                 }
            });
        }
    });

});