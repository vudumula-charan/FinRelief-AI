import pytest


def create_borrower(client, auth_headers):
    resp = client.post(
        "/api/borrowers",
        headers=auth_headers,
        json={
            "first_name": "Loan",
            "last_name": "Test",
            "monthly_income": 8000.0,
            "credit_score": 680,
        },
    )
    return resp.json()["id"]


class TestLoanCRUD:
    def test_create_loan(self, client, auth_headers):
        borrower_id = create_borrower(client, auth_headers)
        response = client.post(
            "/api/loans",
            headers=auth_headers,
            json={
                "borrower_id": borrower_id,
                "loan_name": "Personal Loan",
                "lender_name": "HDFC Bank",
                "loan_type": "personal",
                "principal_amount": 50000.0,
                "outstanding_amount": 35000.0,
                "interest_rate": 12.5,
                "emi_amount": 1500.0,
                "tenure_months": 36,
                "overdue_months": 2,
                "status": "active",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["loan_name"] == "Personal Loan"
        assert data["outstanding_amount"] == 35000.0

    def test_list_loans(self, client, auth_headers):
        borrower_id = create_borrower(client, auth_headers)
        client.post(
            "/api/loans",
            headers=auth_headers,
            json={
                "borrower_id": borrower_id,
                "loan_name": "Car Loan",
                "lender_name": "SBI",
                "loan_type": "car",
                "principal_amount": 300000.0,
                "outstanding_amount": 200000.0,
                "interest_rate": 8.5,
                "emi_amount": 6500.0,
                "tenure_months": 60,
            },
        )
        response = client.get("/api/loans", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["total"] >= 1

    def test_get_loan(self, client, auth_headers):
        borrower_id = create_borrower(client, auth_headers)
        create_resp = client.post(
            "/api/loans",
            headers=auth_headers,
            json={
                "borrower_id": borrower_id,
                "loan_name": "Home Loan",
                "lender_name": "ICICI",
                "loan_type": "home",
                "principal_amount": 2000000.0,
                "outstanding_amount": 1500000.0,
                "interest_rate": 8.0,
                "emi_amount": 15000.0,
                "tenure_months": 240,
            },
        )
        loan_id = create_resp.json()["id"]

        response = client.get(f"/api/loans/{loan_id}", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["loan_name"] == "Home Loan"

    def test_update_loan(self, client, auth_headers):
        borrower_id = create_borrower(client, auth_headers)
        create_resp = client.post(
            "/api/loans",
            headers=auth_headers,
            json={
                "borrower_id": borrower_id,
                "loan_name": "Education Loan",
                "lender_name": "Axis",
                "loan_type": "education",
                "principal_amount": 200000.0,
                "outstanding_amount": 180000.0,
                "interest_rate": 10.0,
                "emi_amount": 5000.0,
                "tenure_months": 48,
            },
        )
        loan_id = create_resp.json()["id"]

        response = client.put(
            f"/api/loans/{loan_id}",
            headers=auth_headers,
            json={"outstanding_amount": 170000.0, "overdue_months": 3},
        )
        assert response.status_code == 200
        assert response.json()["outstanding_amount"] == 170000.0
        assert response.json()["overdue_months"] == 3

    def test_delete_loan(self, client, auth_headers):
        borrower_id = create_borrower(client, auth_headers)
        create_resp = client.post(
            "/api/loans",
            headers=auth_headers,
            json={
                "borrower_id": borrower_id,
                "loan_name": "Delete Me",
                "lender_name": "Test Bank",
                "loan_type": "personal",
                "principal_amount": 10000.0,
                "outstanding_amount": 5000.0,
                "interest_rate": 12.0,
                "emi_amount": 500.0,
                "tenure_months": 12,
            },
        )
        loan_id = create_resp.json()["id"]

        response = client.delete(f"/api/loans/{loan_id}", headers=auth_headers)
        assert response.status_code == 200

    def test_filter_by_borrower(self, client, auth_headers):
        borrower_id = create_borrower(client, auth_headers)
        client.post(
            "/api/loans",
            headers=auth_headers,
            json={
                "borrower_id": borrower_id,
                "loan_name": "Filtered Loan",
                "lender_name": "Test",
                "loan_type": "personal",
                "principal_amount": 10000.0,
                "outstanding_amount": 8000.0,
                "interest_rate": 10.0,
                "emi_amount": 500.0,
                "tenure_months": 24,
            },
        )
        response = client.get(
            "/api/loans",
            headers=auth_headers,
            params={"borrower_id": borrower_id},
        )
        assert response.status_code == 200
        for item in response.json()["items"]:
            assert item["borrower_id"] == borrower_id

    def test_filter_by_status(self, client, auth_headers):
        borrower_id = create_borrower(client, auth_headers)
        client.post(
            "/api/loans",
            headers=auth_headers,
            json={
                "borrower_id": borrower_id,
                "loan_name": "Active Loan",
                "lender_name": "Test",
                "loan_type": "personal",
                "principal_amount": 10000.0,
                "outstanding_amount": 8000.0,
                "interest_rate": 10.0,
                "emi_amount": 500.0,
                "tenure_months": 24,
                "status": "active",
            },
        )
        response = client.get(
            "/api/loans",
            headers=auth_headers,
            params={"status": "active"},
        )
        assert response.status_code == 200
