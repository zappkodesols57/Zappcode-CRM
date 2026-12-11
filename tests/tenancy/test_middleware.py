import pytest

pytestmark = [pytest.mark.django_db, pytest.mark.urls("tests.urls")]


def test_resolves_org_from_subdomain_and_sets_db_context(client, org_a, org_b):
    resp = client.get("/whoami/", HTTP_HOST="org-a.localhost")

    assert resp.status_code == 200
    assert resp.json() == {"org": "org-a", "db_org_id": str(org_a.pk)}


def test_resolves_org_from_header(client, org_a, org_b):
    resp = client.get("/whoami/", HTTP_X_ORG_SLUG="org-b")

    assert resp.status_code == 200
    assert resp.json()["org"] == "org-b"


def test_resolves_org_from_session(client, org_a, org_b):
    session = client.session
    session["org_slug"] = "org-a"
    session.save()

    resp = client.get("/whoami/")

    assert resp.json()["org"] == "org-a"


def test_subdomain_wins_over_header(client, org_a, org_b):
    resp = client.get("/whoami/", HTTP_HOST="org-a.localhost", HTTP_X_ORG_SLUG="org-b")

    assert resp.json()["org"] == "org-a"


def test_no_slug_means_no_org(client, org_a):
    resp = client.get("/whoami/")

    assert resp.status_code == 200
    assert resp.json() == {"org": None, "db_org_id": None}


def test_unknown_slug_returns_404(client, org_a):
    resp = client.get("/whoami/", HTTP_X_ORG_SLUG="no-such-org")

    assert resp.status_code == 404


def test_inactive_org_is_blocked(client, org_a, org_b):
    org_b.is_active = False
    org_b.save()

    resp = client.get("/whoami/", HTTP_HOST="org-b.localhost")

    assert resp.status_code == 403
    # the other org still works
    assert client.get("/whoami/", HTTP_HOST="org-a.localhost").status_code == 200
