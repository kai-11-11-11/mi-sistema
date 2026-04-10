document.addEventListener("DOMContentLoaded", () => {
    const elementos = document.querySelectorAll('[data-bs-toggle="popover"]');
    if (!elementos.length || !window.bootstrap) {
        return;
    }
    elementos.forEach((elemento) => {
        new bootstrap.Popover(elemento, {
            container: "body",
            trigger: "focus",
        });
    });
});
