from unittest import mock

import ai_services


def test_chat_completion_uses_configured_api_and_strips_response(monkeypatch):
    monkeypatch.setenv("JARVIS_AI_API_KEY", "jarvis-key")
    monkeypatch.setenv("OPENAI_API_KEY", "openai-key")
    response = mock.MagicMock()
    response.json.return_value = {"choices": [{"message": {"content": "  Hello!  "}}]}

    with mock.patch.object(ai_services.requests, "post", return_value=response) as post:
        answer = ai_services.chat_completion(
            {"base_url": "https://api.example.com/v1/", "model": "test-model"},
            [{"role": "user", "content": "Hi"}],
            temperature=0,
        )

    assert answer == "Hello!"
    post.assert_called_once_with(
        "https://api.example.com/v1/chat/completions",
        headers={"Authorization": "Bearer jarvis-key"},
        json={"model": "test-model", "messages": [{"role": "user", "content": "Hi"}], "temperature": 0},
        timeout=60,
    )


def test_chat_completion_returns_none_when_api_fails(monkeypatch):
    monkeypatch.delenv("JARVIS_AI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    with mock.patch.object(
        ai_services.requests,
        "post",
        side_effect=ai_services.requests.exceptions.ConnectionError,
    ):
        assert ai_services.chat_completion(
            {"base_url": "http://localhost:1/v1", "model": "test-model"},
            [{"role": "user", "content": "Hi"}],
        ) is None
