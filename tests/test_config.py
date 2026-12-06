from pathlib import Path

from pydantic import SecretStr

from yan_ai_agent_python.config import Settings, resolve_env_file


def test_resolve_env_file_falls_back_to_project_root(
    tmp_path: Path,
    monkeypatch,
) -> None:
    package_dir = tmp_path / "src" / "yan_ai_agent_python"
    package_dir.mkdir(parents=True)
    project_env = tmp_path / ".env"
    project_env.write_text(
        "OPENAI_API_KEY=repo-key\nOPENAI_BASE_URL=https://repo.example/v1\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(package_dir)

    env_file = resolve_env_file(project_root=tmp_path)
    settings = Settings(_env_file=env_file)

    assert env_file == project_env
    assert settings.openai_api_key == SecretStr("repo-key")
    assert settings.openai_base_url == "https://repo.example/v1"
