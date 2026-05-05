document.addEventListener('DOMContentLoaded', () => {
    const inputBuscar = document.getElementById('buscarProducto');
    const filas = document.querySelectorAll('tbody tr');

    inputBuscar.addEventListener('input', () => {
        const valorBusqueda = inputBuscar.value.toLowerCase();

        filas.forEach((fila) => {
            const celdas = fila.querySelectorAll('td');
            const textoFila = Array.from(celdas).map(celda => celda.textContent.toLowerCase()).join(' ');
            
            if (textoFila.includes(valorBusqueda)) {
                fila.style.display = ''; // Mostrar la fila
            } else {
                fila.style.display = 'none'; // Ocultar la fila
            }
        });
    });
});


// JavaScript para ocultar los mensajes de flash después de un tiempo
document.addEventListener("DOMContentLoaded", function () {
    const flashMessages = document.getElementById("flash-messages");

    if (flashMessages) {
        // Después de 5 segundos, los mensajes se desvanecen
        setTimeout(function () {
            flashMessages.style.transition = "opacity 0.5s ease-out";
            flashMessages.style.opacity = 0;

            // Después de la animación de desaparición, ocultamos el contenedor
            setTimeout(function () {
                flashMessages.style.display = "none";
            }, 200);  // Duración de la transición en milisegundos
        }, 2000); // 5 segundos antes de que comience la animación de desaparición
    }
});
