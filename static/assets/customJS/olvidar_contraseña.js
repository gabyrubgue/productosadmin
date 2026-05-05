document.addEventListener("DOMContentLoaded", () => {
    const emailInput = document.getElementById("userEmail");
    const sendCodeButton = document.querySelector(".enviarcode");  // Botón de Enviar código
    const confirmButton = document.getElementById("confirmButton");
    const codeInput = document.querySelector("input[placeholder='Código']");

    // Enviar código
    sendCodeButton.addEventListener("click", () => {
        const email = emailInput.value.trim();
    
        if (email === "") {
            Swal.fire({
                icon: "error",
                title: "Error",
                text: "Por favor, ingresa un correo electrónico válido.",
            });
        } else {
            fetch("/olvidar_contraseña", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ userEmail: email }),
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error("Error en la respuesta del servidor");
                }
                return response.json();
            })
            .then(data => {
                if (data.success) {
                    Swal.fire({
                        icon: "info",
                        title: "Código enviado",
                        text: "Hemos enviado un código a tu correo electrónico.",
                    });
                } else {
                    Swal.fire({
                        icon: "error",
                        title: "Error",
                        text: data.message || "Hubo un problema al enviar el código.",
                    });
                }
            })
            .catch(error => {
                console.error("Error al procesar la solicitud:", error);
                Swal.fire({
                    icon: "error",
                    title: "Error",
                    text: "Hubo un problema al enviar el código. Intenta nuevamente.",
                });
            });
        }
    });
    
    
    confirmButton.addEventListener("click", (event) => {
        event.preventDefault();
    
        const code = codeInput.value.trim();
    
        if (!/^\d{6}$/.test(code)) {
            Swal.fire({
                icon: "error",
                title: "Código inválido",
                text: "El código debe ser de 6 dígitos.",
            });
        } else {
            fetch("/verificar_codigo", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    codigo: code,
                    email: emailInput.value.trim(),
                }),
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    Swal.fire({
                        icon: "success",
                        title: "Código correcto",
                        text: "Redirigiendo para cambiar contraseña...",
                    }).then(() => {
                        window.location.href = data.redirect_url;
                    });
                } else {
                    Swal.fire({
                        icon: "error",
                        title: "Error",
                        text: data.message || "Código incorrecto. Inténtalo nuevamente.",
                    });
                }
            })
            .catch(error => {
                console.error("Error al procesar la solicitud:", error);
                Swal.fire({
                    icon: "error",
                    title: "Error",
                    text: "Hubo un problema al verificar el código. Intenta nuevamente.",
                });
            });
        }
    });
    
});

fetch("/verificar_codigo", {
    method: "POST",
    headers: {
        "Content-Type": "application/json",
    },
    body: JSON.stringify({
        codigo: code,
        email: emailInput.value.trim()
    }),
})
.then(response => response.json())
.then(data => {
    if (data.success) {
        Swal.fire({
            icon: "success",
            title: "Código verificado",
            text: "Redirigiendo a cambiar contraseña...",
        }).then(() => {
            window.location.href = data.redirect_url;
        });
    } else {
        Swal.fire({
            icon: "error",
            title: "Error",
            text: data.message || "Código incorrecto.",
        });
    }
})
.catch(error => {
    Swal.fire({
        icon: "error",
        title: "Error",
        text: "Hubo un problema al verificar el código. Intenta nuevamente.",
    });
});




document.addEventListener("DOMContentLoaded", () => {
    const resendCodeButton = document.querySelector("button[type='button']:nth-child(2)"); // Botón de Reenviar código
    resendCodeButton.addEventListener("click", () => {
        const email = emailInput.value.trim();
    
        if (email === "") {
            Swal.fire({
                icon: "error",
                title: "Error",
                text: "Por favor, ingresa un correo electrónico válido antes de reenviar el código.",
            });
        } else {
            fetch("/reenviar_codigo", {  // Asegúrate de usar la ruta correcta
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ userEmail: email }),
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    Swal.fire({
                        icon: "success",
                        title: "Éxito",
                        text: data.message,  // Usar el mensaje de la respuesta
                    });
                } else {
                    Swal.fire({
                        icon: "error",
                        title: "Error",
                        text: data.message || "Hubo un problema al reenviar el código.",
                    });
                }
            })
            .catch(error => {
                console.error("Error al procesar la solicitud:", error);
                Swal.fire({
                    icon: "error",
                    title: "Error",
                    text: "Hubo un problema al reenviar el código. Intenta nuevamente.",
                });
            });
        }
    });
});   