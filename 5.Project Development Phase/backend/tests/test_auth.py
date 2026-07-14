import pytest


class TestRegistration:
    def test_register_success(self, client):
        response = client.post("/api/auth/register", json={
            "email": "new@example.com",
            "full_name": "New User",
            "password": "StrongPass1!",
        })
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "new@example.com"
        assert data["full_name"] == "New User"
        assert "id" in data

    def test_register_duplicate_email(self, client, test_user):
        response = client.post("/api/auth/register", json={
            "email": "test@example.com",
            "full_name": "Another User",
            "password": "StrongPass1!",
        })
        assert response.status_code == 400

    def test_register_weak_password(self, client):
        response = client.post("/api/auth/register", json={
            "email": "weak@example.com",
            "full_name": "Weak User",
            "password": "weak",
        })
        assert response.status_code == 422

    def test_register_invalid_email(self, client):
        response = client.post("/api/auth/register", json={
            "email": "not-an-email",
            "full_name": "Bad Email",
            "password": "StrongPass1!",
        })
        assert response.status_code == 422


class TestLogin:
    def test_login_success(self, client, test_user):
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "TestPass123!",
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password(self, client, test_user):
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "WrongPassword1!",
        })
        assert response.status_code == 401

    def test_login_nonexistent_user(self, client):
        response = client.post("/api/auth/login", json={
            "email": "nobody@example.com",
            "password": "TestPass123!",
        })
        assert response.status_code == 401


class TestProfile:
    def test_get_profile(self, client, auth_headers):
        response = client.get("/api/auth/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"

    def test_get_profile_no_auth(self, client):
        response = client.get("/api/auth/me")
        assert response.status_code == 403

    def test_update_profile(self, client, auth_headers):
        response = client.put(
            "/api/auth/me",
            headers=auth_headers,
            json={
                "full_name": "Updated Name",
            },
        )
        assert response.status_code == 200
        assert response.json()["full_name"] == "Updated Name"


class TestPasswordChange:
    def test_change_password_success(self, client, auth_headers):
        response = client.post(
            "/api/auth/change-password",
            headers=auth_headers,
            json={
                "current_password": "TestPass123!",
                "new_password": "NewPass123!",
            },
        )
        assert response.status_code == 200

    def test_change_password_wrong_current(self, client, auth_headers):
        response = client.post(
            "/api/auth/change-password",
            headers=auth_headers,
            json={
                "current_password": "WrongPass1!",
                "new_password": "NewPass123!",
            },
        )
        assert response.status_code == 400


class TestRefreshToken:
    def test_refresh_token_success(self, client, test_user):
        login_resp = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "TestPass123!",
        })
        refresh_token = login_resp.json()["refresh_token"]

        response = client.post("/api/auth/refresh", json={
            "refresh_token": refresh_token,
        })
        assert response.status_code == 200
        assert "access_token" in response.json()

    def test_refresh_invalid_token(self, client):
        response = client.post("/api/auth/refresh", json={
            "refresh_token": "invalid.token.here",
        })
        assert response.status_code == 401


class TestLogout:
    def test_logout_success(self, client, test_user, auth_headers):
        login_resp = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "TestPass123!",
        })
        refresh_token = login_resp.json()["refresh_token"]

        response = client.post(
            "/api/auth/logout",
            headers=auth_headers,
            json={"refresh_token": refresh_token},
        )
        assert response.status_code == 200


class TestForgotPassword:
    def test_forgot_password(self, client):
        response = client.post("/api/auth/forgot-password", json={
            "email": "test@example.com",
        })
        assert response.status_code == 200
        assert "message" in response.json()


class TestSuperUser:
    def test_superuser_endpoint_removed(self, client):
        response = client.post("/api/auth/create-superuser")
        assert response.status_code == 404
