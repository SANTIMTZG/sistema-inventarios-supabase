"""Controles Gradio estilables que evitan popups nativos del navegador."""

import gradio as gr


MONTHS = (
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
)


def dashboard_dropdown(*args, **kwargs):
    """Force Gradio's filterable listbox instead of a native select popup."""
    classes = list(kwargs.pop("elem_classes", []) or [])
    if "dashboard-dropdown" not in classes:
        classes.append("dashboard-dropdown")
    kwargs["elem_classes"] = classes
    kwargs.setdefault("filterable", True)
    return gr.Dropdown(*args, **kwargs)


def _calendar_heading(month_index: int, year: int = 2025) -> str:
    return (
        '<div class="dashboard-calendar-title">'
        f"<strong>{MONTHS[month_index]} de {year}</strong>"
        "<span>Selecciona una fecha</span></div>"
    )


def _move_month(month_index: int, direction: int):
    next_month = (int(month_index) + direction) % 12
    return next_month, _calendar_heading(next_month)


def _format_date(day: str, month_index: int) -> str:
    return f"{int(day):02d}/{int(month_index) + 1:02d}/2025"


def dashboard_date_picker(
    *,
    label: str,
    value: str = "14/11/2025",
    info: str = "",
    elem_classes: list[str] | None = None,
):
    """Render an in-app calendar whose popup can use dashboard tokens."""
    classes = [*(elem_classes or []), "dashboard-date-picker"]
    with gr.Column(elem_classes=classes):
        date_value = gr.Textbox(
            label=label,
            value=value,
            info=info or None,
            placeholder="DD/MM/AAAA",
            elem_classes=["dashboard-date-value"],
        )
        open_calendar = gr.Button(
            "Abrir calendario",
            elem_classes=["dashboard-calendar-trigger"],
        )
        month_state = gr.State(10)
        with gr.Group(
            visible=False,
            elem_classes=["dashboard-calendar-popover"],
        ) as calendar:
            with gr.Row(elem_classes=["dashboard-calendar-header"]):
                previous = gr.Button(
                    "‹",
                    elem_classes=["dashboard-calendar-nav"],
                )
                heading = gr.HTML(_calendar_heading(10))
                next_month = gr.Button(
                    "›",
                    elem_classes=["dashboard-calendar-nav"],
                )
            gr.HTML(
                """
                <div class="dashboard-calendar-weekdays">
                  <span>do.</span><span>lu.</span><span>ma.</span><span>mi.</span>
                  <span>ju.</span><span>vi.</span><span>sá.</span>
                </div>
                """
            )
            day = gr.Radio(
                [str(number) for number in range(1, 31)],
                value="14",
                show_label=False,
                elem_classes=["dashboard-calendar-days"],
            )
            with gr.Row(elem_classes=["dashboard-calendar-footer"]):
                clear = gr.Button("Borrar")
                today = gr.Button("Hoy")

    open_calendar.click(
        lambda: gr.update(visible=True),
        outputs=[calendar],
    )
    previous.click(
        lambda month: _move_month(month, -1),
        inputs=[month_state],
        outputs=[month_state, heading],
    )
    next_month.click(
        lambda month: _move_month(month, 1),
        inputs=[month_state],
        outputs=[month_state, heading],
    )
    day.input(
        lambda selected, month: (
            _format_date(selected, month),
            gr.update(visible=False),
        ),
        inputs=[day, month_state],
        outputs=[date_value, calendar],
    )
    clear.click(
        lambda: ("", gr.update(visible=False)),
        outputs=[date_value, calendar],
    )
    today.click(
        lambda: ("14/11/2025", gr.update(visible=False)),
        outputs=[date_value, calendar],
    )
    return date_value
