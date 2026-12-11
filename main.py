import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv

from utils.ai_processor import process_dialog_with_ai
from utils.pdf_generator import generate_pdf


PROJECT_ROOT = Path(__file__).resolve().parent
REPORTS_DIR = PROJECT_ROOT / "reports"


def read_transcript(file_path: str | None) -> str:
    if file_path:
        transcript_path = Path(file_path)
        if not transcript_path.is_file():
            raise FileNotFoundError(f"Файл транскрибации не найден: {transcript_path}")
        text = transcript_path.read_text(encoding="utf-8").strip()
    else:
        print("Введите транскрибацию диалога. Завершите ввод пустой строкой:")
        lines = []
        while True:
            try:
                line = input()
            except EOFError:
                break
            if not line:
                break
            lines.append(line)
        text = "\n".join(lines).strip()

    if not text:
        raise ValueError("Транскрибация пуста.")
    return text


def create_report(transcript: str) -> Path:
    report_data = process_dialog_with_ai(transcript)
    return generate_pdf(report_data, REPORTS_DIR)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Создание PDF-отчёта по диалогу с клиентом"
    )
    parser.add_argument(
        "file",
        nargs="?",
        help="Путь к текстовой транскрибации",
    )
    parser.add_argument(
        "--api",
        action="store_true",
        help="Запустить Flask API вместо интерактивного CLI",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Адрес хоста для Flask API",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=5000,
        help="Порт для Flask API",
    )
    return parser


def run_api(host: str, port: int) -> None:
    from flask import Flask, jsonify, request, send_from_directory

    app = Flask(__name__)

    @app.post("/api/reports")
    def create_report_api():
        payload = request.get_json(silent=True) or {}
        transcript_value = payload.get("transcript")
        transcript = (
            transcript_value.strip()
            if isinstance(transcript_value, str)
            else ""
        )
        if not transcript:
            return jsonify({"error": "Поле transcript обязательно"}), 400

        try:
            report_path = create_report(transcript)
        except Exception as exc:
            return jsonify({"error": str(exc)}), 500

        return jsonify(
            {
                "message": "Отчёт успешно создан",
                "path": str(report_path),
                "download_url": f"/api/reports/{report_path.name}",
            }
        ), 201

    @app.get("/api/reports/<path:filename>")
    def download_report(filename: str):
        return send_from_directory(
            REPORTS_DIR,
            filename,
            as_attachment=True,
        )

    app.run(host=host, port=port)


def main() -> int:
    load_dotenv(PROJECT_ROOT / ".env")
    args = build_parser().parse_args()

    if args.api:
        run_api(args.host, args.port)
        return 0

    try:
        transcript = read_transcript(args.file)
        report_path = create_report(transcript)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1

    print(f"Отчёт успешно создан: {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
