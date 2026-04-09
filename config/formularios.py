from django import forms


class FormularioBootstrapMixin:
    """Aplica clases de Bootstrap 5 a los campos del formulario."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nombre, campo in self.fields.items():
            widget = campo.widget
            clases_actuales = widget.attrs.get("class", "")

            if isinstance(widget, forms.CheckboxInput):
                clase = "form-check-input"
            elif isinstance(widget, forms.CheckboxSelectMultiple):
                clase = ""
            elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
                clase = "form-select"
            elif isinstance(widget, forms.RadioSelect):
                clase = ""
            else:
                clase = "form-control"

            widget.attrs["class"] = f"{clases_actuales} {clase}".strip()

            if campo.required and not isinstance(widget, (forms.CheckboxInput, forms.CheckboxSelectMultiple)):
                widget.attrs.setdefault("required", "required")

            if nombre in {"descripcion", "comentario_resena"}:
                widget.attrs.setdefault("rows", 4)

        self.secciones_renderizables = self._construir_secciones()

    def _construir_secciones(self):
        configuracion = getattr(self, "secciones_config", [])
        secciones = []

        for seccion in configuracion:
            campos = []
            for item in seccion.get("campos", []):
                if isinstance(item, tuple):
                    nombre, columnas = item
                else:
                    nombre, columnas = item, 12

                if nombre in self.fields:
                    campos.append(
                        {
                            "field": self[nombre],
                            "columnas": columnas,
                        }
                    )

            if campos:
                secciones.append(
                    {
                        "titulo": seccion.get("titulo", ""),
                        "descripcion": seccion.get("descripcion", ""),
                        "campos": campos,
                    }
                )

        return secciones

