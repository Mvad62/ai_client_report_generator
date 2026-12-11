import os
import unittest
from unittest.mock import patch

from utils.ai_processor import _parse_json_response, process_dialog_with_ai


class AiProcessorTests(unittest.TestCase):
    def test_parse_json_response(self):
        data = _parse_json_response(
            '{"client_name":"Иван","topic":"CRM","main_request":"Настройка",'
            '"mood":"Спокоен","next_steps":"Назначить звонок"}'
        )

        self.assertEqual(data["client_name"], "Иван")
        self.assertEqual(data["next_steps"], "Назначить звонок")

    def test_missing_fields_get_defaults(self):
        data = _parse_json_response('{"client_name":"Мария"}')

        self.assertEqual(data["client_name"], "Мария")
        self.assertEqual(data["topic"], "Не указано")

    def test_invalid_json_raises(self):
        with self.assertRaises(RuntimeError):
            _parse_json_response("not json")

    @patch.dict(
        os.environ,
        {
            "ANYMODEL_KEY": "test-key",
            "ANYMODEL_BASE_URL": "https://anymodel.example/v1",
            "ANYMODEL_MODEL": "test-model",
        },
    )
    @patch("utils.ai_processor.OpenAI")
    def test_uses_anymodel_settings_and_chat_completions(self, openai_client):
        client = openai_client.return_value
        client.chat.completions.create.return_value.choices[
            0
        ].message.content = (
            '{"client_name":"Иван","topic":"CRM","main_request":"Настройка",'
            '"mood":"Спокоен","next_steps":"Назначить звонок"}'
        )

        report = process_dialog_with_ai("Обсуждение настройки CRM")

        openai_client.assert_called_once_with(
            api_key="test-key",
            base_url="https://anymodel.example/v1",
        )
        client.chat.completions.create.assert_called_once()
        request = client.chat.completions.create.call_args.kwargs
        self.assertEqual(request["model"], "test-model")
        self.assertEqual(request["messages"][1]["content"],
                         "Транскрибация диалога:\nОбсуждение настройки CRM")
        self.assertEqual(request["response_format"], {"type": "json_object"})
        self.assertEqual(report["client_name"], "Иван")

    @patch.dict(os.environ, {"ANYMODEL_KEY": ""})
    def test_missing_anymodel_settings_raise_clear_error(self):
        with self.assertRaisesRegex(RuntimeError, "ANYMODEL_KEY"):
            process_dialog_with_ai("Тестовый диалог")


if __name__ == "__main__":
    unittest.main()
