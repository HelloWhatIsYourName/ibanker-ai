import tempfile
import unittest
from pathlib import Path
from urllib.error import URLError

from ibanker_ai.config import load_deepseek_config
from ibanker_ai.llm import DeepSeekClient, LLMRequestError


class ConfigLlmTests(unittest.TestCase):
    def test_load_deepseek_config_prefers_environment(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env"
            env_file.write_text(
                "DEEPSEEK_API_KEY=from-file\nDEEPSEEK_MODEL=deepseek-chat\n",
                encoding="utf-8",
            )

            config = load_deepseek_config(
                env={"DEEPSEEK_API_KEY": "from-env", "DEEPSEEK_MODEL": "deepseek-reasoner"},
                env_file=env_file,
            )

            self.assertEqual(config.api_key, "from-env")
            self.assertEqual(config.model, "deepseek-reasoner")

    def test_load_deepseek_config_reads_dotenv_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env"
            env_file.write_text("DEEPSEEK_API_KEY=from-file\n", encoding="utf-8")

            config = load_deepseek_config(env={}, env_file=env_file)

            self.assertEqual(config.api_key, "from-file")
            self.assertEqual(config.model, "deepseek-chat")
            self.assertEqual(config.base_url, "https://api.deepseek.com")

    def test_load_deepseek_config_reads_custom_ca_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            ca_path = Path(tmpdir) / "proxy-ca.pem"
            env_file = Path(tmpdir) / ".env"
            env_file.write_text(f"DEEPSEEK_API_KEY=key\nDEEPSEEK_CA_BUNDLE={ca_path}\n", encoding="utf-8")

            config = load_deepseek_config(env={}, env_file=env_file)

            self.assertEqual(config.ca_bundle, str(ca_path))

    def test_deepseek_client_builds_chat_completion_payload(self) -> None:
        calls = []

        def fake_transport(url, headers, payload):
            calls.append((url, headers, payload))
            return {"choices": [{"message": {"content": "结构化回答"}}]}

        config = load_deepseek_config(env={"DEEPSEEK_API_KEY": "key"}, env_file=None)
        client = DeepSeekClient(config=config, transport=fake_transport)

        response = client.complete("总结机器人机会", system_prompt="你是投研助理")

        self.assertEqual(response, "结构化回答")
        self.assertEqual(calls[0][0], "https://api.deepseek.com/chat/completions")
        self.assertEqual(calls[0][1]["Authorization"], "Bearer key")
        self.assertEqual(calls[0][2]["model"], "deepseek-chat")
        self.assertEqual(calls[0][2]["messages"][0]["role"], "system")
        self.assertEqual(calls[0][2]["messages"][1]["content"], "总结机器人机会")

    def test_deepseek_client_wraps_url_errors_with_helpful_message(self) -> None:
        def failing_transport(url, headers, payload):
            raise URLError("certificate verify failed: self-signed certificate in certificate chain")

        config = load_deepseek_config(env={"DEEPSEEK_API_KEY": "key"}, env_file=None)
        client = DeepSeekClient(config=config, transport=failing_transport)

        with self.assertRaises(LLMRequestError) as ctx:
            client.complete("测试")

        self.assertIn("DeepSeek 请求失败", str(ctx.exception))
        self.assertIn("证书", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
