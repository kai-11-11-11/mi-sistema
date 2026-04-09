document.addEventListener("DOMContentLoaded", () => {
    const normalizarTexto = (texto) =>
        (texto || "")
            .toLowerCase()
            .normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "")
            .trim();

    document.querySelectorAll("[data-catalogo-panel]").forEach((panel) => {
        const buscador = panel.querySelector("[data-catalogo-search]");
        const filtros = Array.from(panel.querySelectorAll("[data-catalogo-filter]"));
        const tarjetas = Array.from(panel.querySelectorAll("[data-catalogo-item]"));
        const estadoVacio = panel.querySelector("[data-catalogo-empty]");
        const contadorSeleccionados = document.querySelector("[data-catalogo-selected-count]");

        if (!tarjetas.length) {
            return;
        }

        let filtroActivo = "todos";

        const actualizarContador = () => {
            if (!contadorSeleccionados) {
                return;
            }

            const totalSeleccionados = tarjetas.filter((tarjeta) => {
                const input = tarjeta.querySelector(".catalogo-visual-card__input");
                return Boolean(input?.checked);
            }).length;

            contadorSeleccionados.textContent = totalSeleccionados;
        };

        const aplicarFiltro = () => {
            const termino = normalizarTexto(buscador?.value);
            let visibles = 0;

            tarjetas.forEach((tarjeta) => {
                const texto = normalizarTexto(tarjeta.dataset.catalogoTexto);
                const input = tarjeta.querySelector(".catalogo-visual-card__input");
                const estaSeleccionado = Boolean(input?.checked);
                const esDestacado = tarjeta.dataset.catalogoDestacado === "true";
                tarjeta.dataset.catalogoSeleccionado = estaSeleccionado ? "true" : "false";

                const coincideBusqueda = !termino || texto.includes(termino);
                const coincideFiltro =
                    filtroActivo === "todos" ||
                    (filtroActivo === "seleccionados" && estaSeleccionado) ||
                    (filtroActivo === "destacados" && esDestacado) ||
                    (filtroActivo === "personalizados" && !esDestacado);

                const visible = coincideBusqueda && coincideFiltro;
                tarjeta.hidden = !visible;
                if (visible) {
                    visibles += 1;
                }
            });

            if (estadoVacio) {
                estadoVacio.hidden = visibles > 0;
            }

            actualizarContador();
        };

        buscador?.addEventListener("input", aplicarFiltro);

        filtros.forEach((boton) => {
            boton.addEventListener("click", () => {
                filtroActivo = boton.dataset.catalogoFilter || "todos";
                filtros.forEach((item) => item.classList.toggle("is-active", item === boton));
                aplicarFiltro();
            });
        });

        tarjetas.forEach((tarjeta) => {
            const input = tarjeta.querySelector(".catalogo-visual-card__input");
            input?.addEventListener("change", aplicarFiltro);
        });

        actualizarContador();
        aplicarFiltro();
    });
});
