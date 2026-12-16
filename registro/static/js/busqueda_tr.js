
document.getElementById("buscador").addEventListener("keyup", function() {
    let filtro = this.value.toLowerCase();
    let filas = document.querySelectorAll("#tablaAlquileres tr");

    filas.forEach(fila => {
        let textoFila = fila.innerText.toLowerCase(); 
        
        if (textoFila.includes(filtro)) {
            fila.style.display = "";
        } else {
            fila.style.display = "none";
        }
    });
});


function confirmarEliminar(id) {
        if(confirm("¿Estás seguro de eliminar este alquiler?")) {
            // Aquí pondremos la lógica de eliminar luego
            alert("Eliminando ID: " + id);
        }
    }


document.addEventListener("DOMContentLoaded", function() {
        const sidebar = document.getElementById('sidebar');
        const toggleBtn = document.getElementById('toggleSidebar');
        const toggleIcon = document.getElementById('toggleIcon');
        const menuTexts = document.querySelectorAll('.menu-text');

        toggleBtn.addEventListener('click', () => {
            // Cambia el ancho de 64 (256px) a 16 (64px)
            sidebar.classList.toggle('w-64');
            sidebar.classList.toggle('w-16');

            // Oculta/Muestra los textos
            menuTexts.forEach(el => el.classList.toggle('hidden'));

            // Gira la flechita del botón
            toggleIcon.classList.toggle('fa-chevron-left');
            toggleIcon.classList.toggle('fa-chevron-right');
        });
    });