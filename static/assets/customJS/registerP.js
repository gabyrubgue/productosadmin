
function guardarCategoria() {
    const nombreCat = document.getElementById('nueva_categoria').value;

    if (nombreCat.trim() === '') {
        alert('Por favor, ingresa un nombre válido para la categoría.');
        return;
    }

    fetch('/guardar_categoria', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ nombreCat })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert('Categoría agregada exitosamente.');
            // Opcional: recargar la página para actualizar las categorías en el select
            window.location.reload();
        } else {
            alert(data.message || 'Error al guardar la categoría.');
        }
    })
    .catch(error => console.error('Error:', error));
}

// JavaScript para ocultar los mensajes de flash después de un tiempo
document.addEventListener("DOMContentLoaded", function () {
    const flashMessages = document.getElementById("flash-messages");

    if (flashMessages) {
        setTimeout(function () {
            flashMessages.style.transition = "opacity 0.5s ease-out";
            flashMessages.style.opacity = 0;

            // Después de que la animación termine, ocultamos el contenedor
            setTimeout(function () {
                flashMessages.style.display = "none";
            }, 300);  // La duración de la transición en milisegundos
        }, 3000); // Duración del mensaje visible (2 segundos)
    }
});
