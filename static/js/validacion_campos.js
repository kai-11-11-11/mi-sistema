document.addEventListener("DOMContentLoaded", () => {
    const limpiarNumeroContacto = (valor) => {
        const soloDigitos = String(valor || "").replace(/\D+/g, "");
        return soloDigitos.replace(/^0+/, "");
    };

    const manejarAntesDeEscribir = (evento) => {
        const texto = evento.data ?? "";
        if (!texto) {
            return;
        }

        if (!/^\d+$/.test(texto)) {
            evento.preventDefault();
        }
    };

    const manejarPegado = (evento) => {
        const textoPegado = (evento.clipboardData || window.clipboardData).getData("text");
        const valorLimpio = limpiarNumeroContacto(textoPegado);
        if (valorLimpio === textoPegado) {
            return;
        }

        evento.preventDefault();
        const inicio = evento.target.selectionStart ?? evento.target.value.length;
        const fin = evento.target.selectionEnd ?? evento.target.value.length;
        const valorActual = evento.target.value || "";
        evento.target.value = `${valorActual.slice(0, inicio)}${valorLimpio}${valorActual.slice(fin)}`;
        evento.target.dispatchEvent(new Event("input", { bubbles: true }));
    };

    const camposSoloDigitos = document.querySelectorAll("[data-solo-digitos='true']");
    camposSoloDigitos.forEach((campo) => {
        campo.addEventListener("beforeinput", manejarAntesDeEscribir);
        campo.addEventListener("paste", manejarPegado);
        campo.addEventListener("input", () => {
            const valorNormalizado = limpiarNumeroContacto(campo.value);
            if (campo.value !== valorNormalizado) {
                campo.value = valorNormalizado;
            }
        });
        campo.value = limpiarNumeroContacto(campo.value);
    });
});
