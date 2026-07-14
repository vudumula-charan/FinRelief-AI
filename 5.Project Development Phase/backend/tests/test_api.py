import pytest


class TestAISettlementAPI:
    def test_settlement_analysis(self, client, auth_headers):
        response = client.post(
            "/api/ai/settlement",
            headers=auth_headers,
            json={
                "outstanding_amount": 50000,
                "monthly_income": 5000,
                "emi_amount": 1500,
                "monthly_expenses": 2000,
                "overdue_months": 3,
                "interest_rate": 12.0,
                "credit_score": 650,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "debt_to_income_ratio" in data
        assert "settlement_probability" in data
        assert "ai_explanation" in data
        assert data["debt_to_income_ratio"] > 0

    def test_settlement_no_auth(self, client):
        response = client.post(
            "/api/ai/settlement",
            json={
                "outstanding_amount": 50000,
                "monthly_income": 5000,
                "emi_amount": 1500,
                "monthly_expenses": 2000,
                "overdue_months": 3,
                "interest_rate": 12.0,
            },
        )
        assert response.status_code == 403


class TestDashboardAPI:
    def test_empty_dashboard(self, client, auth_headers):
        response = client.get("/api/dashboard", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total_loans"] == 0
        assert data["active_borrowers"] == 0

    def test_dashboard_with_data(self, client, auth_headers):
        borrower_resp = client.post(
            "/api/borrowers",
            headers=auth_headers,
            json={
                "first_name": "Dashboard",
                "last_name": "Test",
                "monthly_income": 6000.0,
            },
        )
        borrower_id = borrower_resp.json()["id"]

        client.post(
            "/api/loans",
            headers=auth_headers,
            json={
                "borrower_id": borrower_id,
                "loan_name": "Dashboard Loan",
                "lender_name": "Test Bank",
                "loan_type": "personal",
                "principal_amount": 30000.0,
                "outstanding_amount": 25000.0,
                "interest_rate": 12.0,
                "emi_amount": 1000.0,
                "tenure_months": 36,
                "overdue_months": 2,
            },
        )

        response = client.get("/api/dashboard", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total_loans"] == 1
        assert data["total_outstanding"] == 25000.0
        assert data["active_borrowers"] == 1


class TestFinancialHealthAPI:
    def test_create_assessment(self, client, auth_headers):
        borrower_resp = client.post(
            "/api/borrowers",
            headers=auth_headers,
            json={
                "first_name": "Financial",
                "last_name": "Test",
                "monthly_income": 5000.0,
                "credit_score": 700,
            },
        )
        borrower_id = borrower_resp.json()["id"]

        response = client.post(
            "/api/financial/health",
            headers=auth_headers,
            json={
                "borrower_id": borrower_id,
                "monthly_income": 5000.0,
                "monthly_expenses": 2000.0,
                "total_emi": 1500.0,
                "savings": 1500.0,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["monthly_income"] == 5000.0
        assert data["debt_to_income_ratio"] == 30.0

    def test_get_assessment(self, client, auth_headers):
        borrower_resp = client.post(
            "/api/borrowers",
            headers=auth_headers,
            json={
                "first_name": "Get",
                "last_name": "Assessment",
                "monthly_income": 6000.0,
            },
        )
        borrower_id = borrower_resp.json()["id"]

        client.post(
            "/api/financial/health",
            headers=auth_headers,
            json={
                "borrower_id": borrower_id,
                "monthly_income": 6000.0,
                "monthly_expenses": 2500.0,
                "total_emi": 1200.0,
                "savings": 2300.0,
            },
        )

        response = client.get(f"/api/financial/health/{borrower_id}", headers=auth_headers)
        assert response.status_code == 200

    def test_get_assessment_not_found(self, client, auth_headers):
        response = client.get("/api/financial/health/9999", headers=auth_headers)
        assert response.status_code == 404


class TestNegotiationAPI:
    def test_generate_negotiation(self, client, auth_headers):
        borrower_resp = client.post(
            "/api/borrowers",
            headers=auth_headers,
            json={
                "first_name": "Negotiate",
                "last_name": "Test",
                "monthly_income": 5000.0,
                "credit_score": 650,
            },
        )
        borrower_id = borrower_resp.json()["id"]

        client.post(
            "/api/loans",
            headers=auth_headers,
            json={
                "borrower_id": borrower_id,
                "loan_name": "Negotiation Loan",
                "lender_name": "HDFC Bank",
                "loan_type": "personal",
                "principal_amount": 50000.0,
                "outstanding_amount": 40000.0,
                "interest_rate": 14.0,
                "emi_amount": 1500.0,
                "tenure_months": 36,
                "overdue_months": 4,
            },
        )

        response = client.post(
            "/api/negotiation/generate",
            headers=auth_headers,
            json={
                "borrower_id": borrower_id,
                "lender_name": "HDFC Bank",
                "negotiation_type": "settlement letter",
                "additional_context": "Experiencing job loss",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert len(data["generated_content"]) > 0
        assert data["lender_name"] == "HDFC Bank"

    def test_list_negotiation_history(self, client, auth_headers):
        response = client.get("/api/negotiation/history", headers=auth_headers)
        assert response.status_code == 200

    def test_delete_negotiation(self, client, auth_headers):
        borrower_resp = client.post(
            "/api/borrowers",
            headers=auth_headers,
            json={
                "first_name": "Del",
                "last_name": "Negotiation",
                "monthly_income": 4000.0,
                "credit_score": 650,
            },
        )
        borrower_id = borrower_resp.json()["id"]

        gen_resp = client.post(
            "/api/negotiation/generate",
            headers=auth_headers,
            json={
                "borrower_id": borrower_id,
                "lender_name": "Test Bank",
                "negotiation_type": "email",
                "additional_context": "Financial hardship",
            },
        )
        assert gen_resp.status_code == 201
        negotiation_id = gen_resp.json()["id"]

        response = client.delete(
            f"/api/negotiation/history/{negotiation_id}",
            headers=auth_headers,
        )
        assert response.status_code == 200


class TestHealthCheck:
    def test_health(self, client):
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_root(self, client):
        response = client.get("/")
        assert response.status_code == 200
        assert "FinRelief AI" in response.json()["name"]
