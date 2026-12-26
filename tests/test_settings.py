import engine.settings as settings


def test_nickname_rules():
    assert settings.valid_nick('masha')
    assert settings.valid_nick('a-1_b')
    for nick in ('a', 'teacher', 'Маша', 'a' * 17, 'a b'):
        assert not settings.valid_nick(nick)


def test_web_defaults_and_toml_overrides(tmp_path, monkeypatch):
    config = tmp_path / 'server.toml'
    monkeypatch.setattr(settings, 'SETTINGS', config)
    assert settings.load_settings()['web_port'] == 8080
    config.write_text('web_port = 9000\nmax_students = 12\n', encoding='utf-8')
    result = settings.load_settings()
    assert result['web_port'] == 9000
    assert result['max_students'] == 12
    assert result['web_host'] == '127.0.0.1'
