import pytest

from tests.factories import UserFactory

pytestmark = [pytest.mark.django_db, pytest.mark.urls("tests.urls")]


@pytest.fixture
def user_a(org_a):
    return UserFactory(org=org_a)


@pytest.fixture
def user_b(org_b):
    return UserFactory(org=org_b)


@pytest.fixture
def platform_admin(db):
    return UserFactory(org=None, is_platform_admin=True)


def test_resolves_org_from_subdomain_and_sets_db_context(client, org_a, org_b, user_a):
    client.force_login(user_a)

    resp = client.get("/whoami/", HTTP_HOST="org-a.localhost")

    assert resp.status_code == 200
    assert resp.json() == {"org": "org-a", "db_org_id": str(org_a.pk)}


def test_resolves_org_from_session(client, org_a, org_b, user_a):
    client.force_login(user_a)
    session = client.session
    session["org_slug"] = "org-a"
    session.save()

    resp = client.get("/whoami/")

    assert resp.json()["org"] == "org-a"


def test_platform_admin_can_use_header(client, org_a, org_b, platform_admin):
    client.force_login(platform_admin)

    resp = client.get("/whoami/", HTTP_X_ORG_SLUG="org-b")

    assert resp.status_code == 200
    assert resp.json()["org"] == "org-b"


def test_header_ignored_for_normal_user(client, org_a, org_b, user_a):
    client.force_login(user_a)

    resp = client.get("/whoami/", HTTP_X_ORG_SLUG="org-b")

    assert resp.status_code == 200
    assert resp.json() == {"org": None, "db_org_id": None}


def test_subdomain_wins_over_header(client, org_a, org_b, platform_admin):
    client.force_login(platform_admin)

    resp = client.get("/whoami/", HTTP_HOST="org-a.localhost", HTTP_X_ORG_SLUG="org-b")

    assert resp.json()["org"] == "org-a"


def test_user_of_org_a_cannot_open_org_b(client, org_a, org_b, user_a):
    client.force_login(user_a)

    resp = client.get("/whoami/", HTTP_HOST="org-b.localhost")

    assert resp.status_code == 403


def test_platform_admin_can_open_any_org(client, org_a, org_b, platform_admin):
    client.force_login(platform_admin)

    resp = client.get("/whoami/", HTTP_HOST="org-b.localhost")

    assert resp.status_code == 200
    assert resp.json()["org"] == "org-b"


def test_anonymous_gets_no_tenant_context(client, org_a):
    resp = client.get("/whoami/", HTTP_HOST="org-a.localhost")

    assert resp.status_code == 200
    assert resp.json() == {"org": None, "db_org_id": None}


def test_no_slug_means_no_org(client, org_a, user_a):
    client.force_login(user_a)

    resp = client.get("/whoami/")

    assert resp.status_code == 200
    assert resp.json() == {"org": None, "db_org_id": None}


def test_unknown_slug_returns_404(client, org_a):
    resp = client.get("/whoami/", HTTP_HOST="no-such-org.localhost")

    assert resp.status_code == 404


def test_inactive_org_is_blocked(client, org_a, org_b, user_a, user_b):
    org_b.is_active = False
    org_b.save()

    client.force_login(user_b)
    assert client.get("/whoami/", HTTP_HOST="org-b.localhost").status_code == 403

    # the other org still works
    client.force_login(user_a)
    assert client.get("/whoami/", HTTP_HOST="org-a.localhost").status_code == 200
