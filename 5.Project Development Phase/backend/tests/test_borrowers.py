import pytest


class TestBorrowerCRUD:
    def test_create_borrower(self, client, auth_headers):
        response = client.post(
            "/api/borrowers",
            headers=auth_headers,
            json={
                "first_name": "John",
                "last_name": "Doe",
                "email": "john@example.com",
                "phone": "1234567890",
                "monthly_income": 5000.0,
                "credit_score": 720,
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["first_name"] == "John"
        assert data["last_name"] == "Doe"
        assert data["monthly_income"] == 5000.0

    def test_list_borrowers(self, client, auth_headers):
        client.post(
            "/api/borrowers",
            headers=auth_headers,
            json={
                "first_name": "Jane",
                "last_name": "Smith",
                "monthly_income": 4000.0,
            },
        )
        response = client.get("/api/borrowers", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        assert len(data["items"]) >= 1

    def test_search_borrowers(self, client, auth_headers):
        client.post(
            "/api/borrowers",
            headers=auth_headers,
            json={
                "first_name": "Searchable",
                "last_name": "Person",
                "monthly_income": 3000.0,
            },
        )
        response = client.get(
            "/api/borrowers",
            headers=auth_headers,
            params={"search": "Searchable"},
        )
        assert response.status_code == 200
        assert response.json()["total"] >= 1

    def test_get_borrower(self, client, auth_headers):
        create_resp = client.post(
            "/api/borrowers",
            headers=auth_headers,
            json={
                "first_name": "Get",
                "last_name": "Me",
                "monthly_income": 6000.0,
            },
        )
        borrower_id = create_resp.json()["id"]

        response = client.get(f"/api/borrowers/{borrower_id}", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["first_name"] == "Get"

    def test_get_borrower_not_found(self, client, auth_headers):
        response = client.get("/api/borrowers/9999", headers=auth_headers)
        assert response.status_code == 404

    def test_update_borrower(self, client, auth_headers):
        create_resp = client.post(
            "/api/borrowers",
            headers=auth_headers,
            json={
                "first_name": "Update",
                "last_name": "Me",
                "monthly_income": 3000.0,
            },
        )
        borrower_id = create_resp.json()["id"]

        response = client.put(
            f"/api/borrowers/{borrower_id}",
            headers=auth_headers,
            json={"first_name": "Updated", "monthly_income": 7000.0},
        )
        assert response.status_code == 200
        assert response.json()["first_name"] == "Updated"
        assert response.json()["monthly_income"] == 7000.0

    def test_delete_borrower(self, client, auth_headers):
        create_resp = client.post(
            "/api/borrowers",
            headers=auth_headers,
            json={
                "first_name": "Delete",
                "last_name": "Me",
                "monthly_income": 4000.0,
            },
        )
        borrower_id = create_resp.json()["id"]

        response = client.delete(f"/api/borrowers/{borrower_id}", headers=auth_headers)
        assert response.status_code == 200

        get_resp = client.get(f"/api/borrowers/{borrower_id}", headers=auth_headers)
        assert get_resp.status_code == 404

    def test_create_borrower_no_auth(self, client):
        response = client.post(
            "/api/borrowers",
            json={
                "first_name": "No",
                "last_name": "Auth",
                "monthly_income": 3000.0,
            },
        )
        assert response.status_code == 403

    def test_invalid_credit_score(self, client, auth_headers):
        response = client.post(
            "/api/borrowers",
            headers=auth_headers,
            json={
                "first_name": "Bad",
                "last_name": "Score",
                "credit_score": 100,
            },
        )
        assert response.status_code == 422

    def test_pagination(self, client, auth_headers):
        for i in range(15):
            client.post(
                "/api/borrowers",
                headers=auth_headers,
                json={
                    "first_name": f"Borrower{i}",
                    "last_name": "Test",
                    "monthly_income": 3000.0,
                },
            )

        response = client.get(
            "/api/borrowers",
            headers=auth_headers,
            params={"page": 1, "per_page": 5},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["per_page"] == 5
        assert data["total"] == 15
        assert data["pages"] == 3
