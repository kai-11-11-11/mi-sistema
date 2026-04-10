document.addEventListener("DOMContentLoaded", () => {
    const elementos = document.querySelectorAll("[data-reveal]");
    const contadores = document.querySelectorAll("[data-countup]");
    if (elementos.length) {
        const observer = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add("is-visible");
                        observer.unobserve(entry.target);
                    }
                });
            },
            {
                threshold: 0.14,
                rootMargin: "0px 0px -40px 0px",
            }
        );

        elementos.forEach((elemento, indice) => {
            elemento.style.setProperty("--reveal-delay", `${indice * 70}ms`);
            observer.observe(elemento);
        });
    }

    if (contadores.length) {
        const animarContador = (elemento) => {
            const objetivo = Number(elemento.dataset.countup || 0);
            const duracion = 900;
            const inicio = performance.now();

            const paso = (instante) => {
                const progreso = Math.min((instante - inicio) / duracion, 1);
                const valor = Math.round(objetivo * (1 - Math.pow(1 - progreso, 3)));
                elemento.textContent = valor;
                if (progreso < 1) {
                    window.requestAnimationFrame(paso);
                } else {
                    elemento.textContent = objetivo;
                }
            };

            window.requestAnimationFrame(paso);
        };

        const observerContador = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting && !entry.target.dataset.counted) {
                        entry.target.dataset.counted = "true";
                        animarContador(entry.target);
                        observerContador.unobserve(entry.target);
                    }
                });
            },
            {
                threshold: 0.45,
            }
        );

        contadores.forEach((contador) => {
            observerContador.observe(contador);
        });
    }

    document.querySelectorAll(".multimedia-showcase").forEach((carrusel) => {
        const tarjetas = document.querySelectorAll(`[data-bs-target="#${carrusel.id}"][data-bs-slide-to]`);
        const slides = Array.from(carrusel.querySelectorAll(".carousel-item"));

        const pausarMedios = (slide) => {
            if (!slide) {
                return;
            }

            slide.querySelectorAll("video.multimedia-video").forEach((video) => {
                video.pause();
                video.currentTime = 0;
            });

            slide.querySelectorAll("iframe[data-embed-src]").forEach((iframe) => {
                if (iframe.getAttribute("src")) {
                    iframe.dataset.embedActivo = "false";
                    iframe.removeAttribute("src");
                }
            });
        };

        const activarMedios = (slide) => {
            if (!slide) {
                return;
            }

            slide.querySelectorAll("video.multimedia-video").forEach((video) => {
                video.muted = true;
                const intento = video.play();
                if (intento && typeof intento.catch === "function") {
                    intento.catch(() => {});
                }
            });

            slide.querySelectorAll("iframe[data-embed-src]").forEach((iframe) => {
                if (iframe.dataset.embedActivo === "true") {
                    return;
                }

                iframe.dataset.embedActivo = "true";
                iframe.setAttribute("src", iframe.dataset.embedSrc || "");
            });
        };

        const activarTarjeta = (indiceActivo) => {
            tarjetas.forEach((tarjeta) => {
                tarjeta.classList.toggle("is-current", tarjeta.dataset.bsSlideTo === String(indiceActivo));
            });
        };

        const sincronizarMultimedia = (indiceActivo) => {
            slides.forEach((slide, indice) => {
                if (indice === indiceActivo) {
                    activarMedios(slide);
                } else {
                    pausarMedios(slide);
                }
            });

            activarTarjeta(indiceActivo);
        };

        if (!tarjetas.length && !slides.length) {
            return;
        }

        carrusel.addEventListener("slid.bs.carousel", (evento) => {
            sincronizarMultimedia(evento.to);
        });

        tarjetas.forEach((tarjeta) => {
            tarjeta.addEventListener("click", () => {
                activarTarjeta(tarjeta.dataset.bsSlideTo);
            });
        });

        sincronizarMultimedia(0);
    });

    document.querySelectorAll(".multimedia-story-card__video").forEach((video) => {
        video.muted = true;
        const intento = video.play();
        if (intento && typeof intento.catch === "function") {
            intento.catch(() => {});
        }
    });

    const overlay = document.getElementById("lightboxOverlay");
    const lightboxImg = document.getElementById("lightboxImage");
    const lightboxCaption = document.getElementById("lightboxCaption");

    const cerrarLightbox = () => {
        if (!overlay) return;
        overlay.classList.remove("is-open");
        overlay.setAttribute("aria-hidden", "true");
        if (lightboxImg) {
            lightboxImg.removeAttribute("src");
        }
        if (lightboxCaption) {
            lightboxCaption.textContent = "";
        }
    };

    const abrirLightbox = (src, caption) => {
        if (!overlay || !lightboxImg) return;
        lightboxImg.src = src;
        lightboxCaption.textContent = caption || "";
        overlay.classList.add("is-open");
        overlay.setAttribute("aria-hidden", "false");
    };

    document.querySelectorAll("[data-lightbox]").forEach((elemento) => {
        elemento.addEventListener("click", (event) => {
            event.preventDefault();
            const src = elemento.dataset.lightboxSrc || elemento.getAttribute("src");
            if (!src) return;
            const caption = elemento.dataset.lightboxCaption || elemento.getAttribute("alt") || "";
            abrirLightbox(src, caption);
        });
    });

    if (overlay) {
        overlay.addEventListener("click", (event) => {
            if (event.target === overlay) {
                cerrarLightbox();
            }
        });
        const botonCerrar = overlay.querySelector(".lightbox-close");
        if (botonCerrar) {
            botonCerrar.addEventListener("click", cerrarLightbox);
        }
        document.addEventListener("keydown", (event) => {
            if (event.key === "Escape") {
                cerrarLightbox();
            }
        });
    }
});
