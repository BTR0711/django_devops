import pytest
from django.contrib.auth.models import User
from clicker.models import ClickScore

pytestmark = pytest.mark.django_db

def test_home(client):
    page = client.get("/")
    assert page.status_code == 200
    assert "Простой кликер" in page.content.decode()

def test_register(client):
    page = client.post("/register/", {"username": "player", "password1": "Qwerty123!", "password2": "Qwerty123!"})
    assert page.url == "/clicker/"
    user = User.objects.get(username="player")
    assert ClickScore.objects.get(user=user).score == 0
    assert "_auth_user_id" in client.session

def test_login(client):
    User.objects.create_user("player", password="qwerty123")
    assert client.post("/accounts/login/", {"username": "player", "password": "123"}).status_code == 200
    assert client.post("/accounts/login/", {"username": "player", "password": "qwerty123"}).url == "/clicker/"

def test_logout(client):
    user = User.objects.create_user("player", password="qwerty123")
    client.force_login(user)
    assert client.post("/accounts/logout/").url == "/"
    assert client.get("/clicker/").status_code == 302

def test_clicker(client):
    assert "/accounts/login/" in client.get("/clicker/").url
    user = User.objects.create_user("player", password="qwerty123")
    client.force_login(user)

    assert "0" in client.get("/clicker/").content.decode()

    client.post("/clicker/")
    assert ClickScore.objects.get(user=user).score == 1

    client.post("/clicker/")
    assert ClickScore.objects.get(user=user).score == 2

def test_isolation(client):
    player1 = User.objects.create_user("player1", password="qwerty123")
    player2 = User.objects.create_user("player2", password="qwerty123")
    ClickScore.objects.create(user=player2, score=5)

    client.force_login(player1)
    client.post("/clicker/")

    assert ClickScore.objects.get(user=player1).score == 1
    assert ClickScore.objects.get(user=player2).score == 5
