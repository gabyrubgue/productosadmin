document.addEventListener("DOMContentLoaded", () => {
    const newPassword = document.getElementById("new_password");
    const confirmPassword = document.getElementById("confirm_password");
    const showPassword = document.getElementById("showPassword");
    const passwordError = document.getElementById("passwordError");
    const submitButton = document.getElementById("submitBtn");

    // Mostrar/ocultar contraseñas
    showPassword.addEventListener("change", () => {
        const type = showPassword.checked ? "text" : "password";
        newPassword.type = type;
        confirmPassword.type = type;
    });

    // Validación de contraseñas al enviar el formulario
    submitButton.addEventListener("click", async (event) => {
        event.preventDefault();

        // Validar que las contraseñas coincidan
        if (newPassword.value !== confirmPassword.value) {
            passwordError.textContent = "Las contraseñas no coinciden.";
            return;
        } else {
            passwordError.textContent = ""; // Limpiar mensaje de error
        }

        // Hacer la solicitud AJAX
        const response = await fetch("/cambiar_contraseña", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                nueva_contrasenia: newPassword.value
            })
        });

        const data = await response.json();

        if (data.success) {
            // SweetAlert para mostrar éxito
            Swal.fire({
                icon: "success",
                title: "Contraseña cambiada con éxito",
                text: "Por favor, inicia sesión nuevamente.",
                confirmButtonText: "Aceptar"
            }).then(() => {
                // Redirigir a la página de login
                window.location.href = data.redirect_url;
            });
        }
        else {
            // Mostrar error si no fue exitoso
            Swal.fire({
                icon: "error",
                title: "Error",
                text: data.message
            });
        }
    });
});
