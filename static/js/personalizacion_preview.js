document.addEventListener("DOMContentLoaded", () => {
    const preview = document.querySelector("[data-preview-brand]");
    if (!preview) {
        return;
    }

    const colorPrimario = document.getElementById("id_color_primario");
    const colorSecundario = document.getElementById("id_color_secundario");
    const colorFondo = document.getElementById("id_color_fondo");
    const colorTexto = document.getElementById("id_color_texto");
    const estiloBorde = document.getElementById("id_estilo_borde");

    const actualizarPreview = () => {
        if (colorPrimario) {
            preview.style.setProperty("--preview-primario", colorPrimario.value || "#0d6efd");
        }
        if (colorSecundario) {
            preview.style.setProperty("--preview-secundario", colorSecundario.value || "#198754");
        }
        if (colorFondo) {
            preview.style.setProperty("--preview-fondo", colorFondo.value || "#ffffff");
        }
        if (colorTexto) {
            preview.style.setProperty("--preview-texto", colorTexto.value || "#212529");
        }
        if (estiloBorde) {
            preview.classList.remove("borde-redondeado", "borde-suave", "borde-cuadrado");
            preview.classList.add(`borde-${estiloBorde.value || "redondeado"}`);
        }
    };

    [colorPrimario, colorSecundario, colorFondo, colorTexto, estiloBorde].forEach((campo) => {
        campo?.addEventListener("input", actualizarPreview);
        campo?.addEventListener("change", actualizarPreview);
    });

    actualizarPreview();
});
