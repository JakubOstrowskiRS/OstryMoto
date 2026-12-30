VALID_RIDE = {"cat": "tor", "km": 22, "image": "img/10-tor-opony.jpg"}


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_list_seeded_rides(client):
    response = client.get("/api/rides")
    rides = response.get_json()
    assert response.status_code == 200
    assert len(rides) == 6
    assert rides[0]["km"] == 44


def test_filter_rides_by_category(client):
    response = client.get("/api/rides?cat=garaz")
    rides = response.get_json()
    assert response.status_code == 200
    assert len(rides) == 2
    assert all(ride["cat"] == "garaz" for ride in rides)


def test_create_read_update_delete_ride(client, admin_headers):
    created = client.post("/api/rides", json=VALID_RIDE, headers=admin_headers)
    assert created.status_code == 201
    ride = created.get_json()
    assert ride["tag"] == "Tor"
    assert ride["km"] == 22

    fetched = client.get(f"/api/rides/{ride['id']}")
    assert fetched.status_code == 200
    assert fetched.get_json()["image"] == VALID_RIDE["image"]

    updated = client.put(
        f"/api/rides/{ride['id']}",
        json={"cat": "ekipa", "km": 30, "image": "img/09-dwoch-na-torze.jpg"},
        headers=admin_headers,
    )
    assert updated.status_code == 200
    assert updated.get_json()["cat"] == "ekipa"
    assert updated.get_json()["km"] == 30

    deleted = client.delete(f"/api/rides/{ride['id']}", headers=admin_headers)
    assert deleted.status_code == 204
    missing = client.get(f"/api/rides/{ride['id']}")
    assert missing.status_code == 404


def test_reject_invalid_ride(client, admin_headers):
    response = client.post(
        "/api/rides",
        json={"cat": "noc", "km": 0, "image": "sekret.txt"},
        headers=admin_headers,
    )
    assert response.status_code == 400
    errors = response.get_json()["errors"]
    assert "cat" in errors
    assert "km" in errors
    assert "image" in errors


def test_contact_is_saved_after_validation(client):
    bad = client.post("/api/contact", json={"name": "A", "email": "zle", "message": "krotko"})
    assert bad.status_code == 400

    good = client.post(
        "/api/contact",
        json={
            "name": "Jakub",
            "email": "jakub@example.com",
            "message": "Chcę ustalić współpracę.",
        },
    )
    assert good.status_code == 201
    assert good.get_json()["name"] == "Jakub"


def test_dynamic_page_is_served(client):
    response = client.get("/trasy")
    assert response.status_code == 200
    assert b"trasy-manage" in response.data


def test_write_without_token_is_rejected(client):
    response = client.post("/api/rides", json=VALID_RIDE)
    assert response.status_code == 401
    assert len(client.get("/api/rides").get_json()) == 6


def test_private_files_are_not_served(client):
    assert client.get("/.env").status_code == 404
    assert client.get("/server/app.py").status_code == 404
    assert client.get("/data/ostrymoto.db").status_code == 404


def test_stats_and_sorting(client):
    stats = client.get("/api/stats")
    assert stats.status_code == 200
    body = stats.get_json()
    assert body["rides"] == 6
    assert body["km"] == 203

    sorted_rides = client.get("/api/rides?sort=km").get_json()
    assert sorted_rides[0]["km"] == 58
    assert client.get("/api/rides?sort=nazwa").status_code == 400


def test_messages_require_token(client, admin_headers):
    created = client.post(
        "/api/contact",
        json={
            "name": "Jakub",
            "email": "jakub@example.com",
            "message": "Wiadomosc testowa formularza.",
        },
    )
    assert created.status_code == 201
    assert client.get("/api/messages").status_code == 401

    listed = client.get("/api/messages", headers=admin_headers)
    assert listed.status_code == 200
    assert listed.get_json()[0]["email"] == "jakub@example.com"


def test_docs_page_is_served(client):
    response = client.get("/dokumentacja")
    assert response.status_code == 200
    assert b"/api/stats" in response.data


def test_security_headers_are_set(client):
    response = client.get("/")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "default-src 'self'" in response.headers["Content-Security-Policy"]
