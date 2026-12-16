document.addEventListener("DOMContentLoaded", function() {
        // Escuchamos clicks en todo el documento
        document.addEventListener("click", function(e) {
            // Si el elemento clickeado es un botón de eliminar existente
            const btn = e.target.closest(".eliminarBtnExistente");
            if (btn) {
                const tarjeta = btn.closest(".animate-fade-in-up");
                if (tarjeta) {
                    tarjeta.remove();
                    // Importante: Llamamos a la función de calcular total que está en tu otro JS
                    if (typeof calcularTotal === "function") {
                        calcularTotal();
                    }
                }
            }
        });

        // También necesitamos que los inputs PRE-CARGADOS recalculen el total si los cambias
        const preciosExistentes = document.querySelectorAll('input[name="precio[]"]');
        preciosExistentes.forEach(input => {
            input.addEventListener("input", function(){
                 if (typeof calcularTotal === "function") {
                    calcularTotal();
                }
            });
        });
    });