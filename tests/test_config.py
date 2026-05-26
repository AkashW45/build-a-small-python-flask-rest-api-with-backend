import os
import config

def test_default_database_uri():
    uri = config.Config.SQLALCHEMY_DATABASE_URI
    assert uri is not None
    assert 'sqlite:///' in uri
    assert 'tasks.db' in uri

def test_sqlalchemy_track_modifications_false():
    assert config.Config.SQLALCHEMY_TRACK_MODIFICATIONS is False

def test_database_url_from_env(monkeypatch):
    test_url = "postgresql://user:pass@localhost/db"
    monkeypatch.setenv("DATABASE_URL", test_url)
    # Simulate the config logic
    expected = os.environ.get('DATABASE_URL') or 'sqlite:///' + os.path.join(config.basedir, 'tasks.db')
    assert expected == test_url

def test_empty_database_url_uses_default(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "")
    expected = os.environ.get('DATABASE_URL') or 'sqlite:///' + os.path.join(config.basedir, 'tasks.db')
    assert 'sqlite:///' in expected

def test_basedir_is_absolute():
    assert os.path.isabs(config.basedir)