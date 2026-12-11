from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape


PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = PROJECT_ROOT / "templates"


def render_report_html(report_data: dict[str, str]) -> str:
    environment = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html", "xml"]),
    )
    template = environment.get_template("report_template.html")
    context = dict(report_data)
    context["generated_at"] = datetime.now().strftime("%d.%m.%Y %H:%M")
    return template.render(**context)


def generate_pdf(report_data: dict[str, str], output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    output_path = output_dir / f"report_{timestamp}.pdf"

    html_content = render_report_html(report_data)
    try:
        from weasyprint import HTML
    except (ImportError, OSError) as exc:
        raise RuntimeError(
            "WeasyPrint не запустился. На Windows установите GTK для "
            "Windows и перезапустите терминал."
        ) from exc

    try:
        HTML(string=html_content, base_url=str(PROJECT_ROOT)).write_pdf(
            str(output_path)
        )
    except (OSError, RuntimeError) as exc:
        raise RuntimeError(f"Не удалось создать PDF-файл: {exc}") from exc
    return output_path
