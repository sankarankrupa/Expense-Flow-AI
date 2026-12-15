from conftest import ALICE, BOB, CAROL, MEALS, SUPPLIES, claim_body


def code(resp):
    return resp.json()["error"]["code"]


def test_lookup_endpoints(client):
    emps = client.get("/api/employees").json()
    assert [e["name"] for e in emps] == ["Carol Manager", "Alice Employee", "Bob Employee"]
    assert emps[1]["managerId"] == 1
    cats = client.get("/api/categories").json()
    assert cats[1] == {
        "id": 2,
        "code": "MEALS",
        "name": "Meals",
        "perClaimLimit": 2000.0,
        "monthlyLimit": 10000.0,
    }


def test_submit_success_ac1(client):
    resp = client.post("/api/claims", json=claim_body(), headers=ALICE)
    assert resp.status_code == 201
    data = resp.json()
    assert data["status"] == "SUBMITTED"
    assert data["amount"] == 1250.5
    assert data["employeeName"] == "Alice Employee"
    assert data["categoryCode"] == "MEALS"
    assert data["categoryName"] == "Meals"
    assert data["decidedAt"] is None


def test_over_limit_ac2_and_boundary_ac3(client):
    over = client.post("/api/claims", json=claim_body(amount=2000.01), headers=ALICE)
    assert over.status_code == 422
    assert code(over) == "OVER_CLAIM_LIMIT"
    exact = client.post("/api/claims", json=claim_body(amount=2000.00), headers=ALICE)
    assert exact.status_code == 201


def test_invalid_amounts_ac4(client):
    for amount in [0, -5, 10.001, 10_000_000, "abc"]:
        resp = client.post("/api/claims", json=claim_body(amount=amount), headers=ALICE)
        assert resp.status_code == 422, amount
        assert code(resp) == "VALIDATION_ERROR", amount


def test_future_date_ac5(client):
    resp = client.post("/api/claims", json=claim_body(expenseDate="2026-12-16"), headers=ALICE)
    assert resp.status_code == 422
    assert code(resp) == "FUTURE_DATE"


def test_blank_description_ac6(client):
    for description in ["", "   ", "x" * 201]:
        resp = client.post("/api/claims", json=claim_body(description=description), headers=ALICE)
        assert resp.status_code == 422
        assert code(resp) == "VALIDATION_ERROR"


def test_bad_payload(client):
    resp = client.post("/api/claims", json={"description": "x"}, headers=ALICE)
    assert resp.status_code == 422
    assert code(resp) == "VALIDATION_ERROR"


def test_unknown_category_ac12(client):
    resp = client.post("/api/claims", json=claim_body(categoryId=99), headers=ALICE)
    assert resp.status_code == 404
    assert code(resp) == "NOT_FOUND"


def test_auth_header_ac13(client):
    for headers in [{}, {"X-Employee-Id": "abc"}, {"X-Employee-Id": "99"}]:
        resp = client.post("/api/claims", json=claim_body(), headers=headers)
        assert resp.status_code == 401
        assert code(resp) == "UNAUTHENTICATED"


def test_approve_ac7(client):
    claim_id = client.post("/api/claims", json=claim_body(), headers=ALICE).json()["id"]
    resp = client.patch(f"/api/claims/{claim_id}/approve", json={"comment": "ok"}, headers=CAROL)
    assert resp.status_code == 200
    assert resp.json()["status"] == "APPROVED"
    assert resp.json()["managerComment"] == "ok"
    assert resp.json()["decidedAt"] is not None


def test_approve_without_body(client):
    claim_id = client.post("/api/claims", json=claim_body(), headers=ALICE).json()["id"]
    resp = client.patch(f"/api/claims/{claim_id}/approve", headers=CAROL)
    assert resp.status_code == 200
    assert resp.json()["managerComment"] is None


def test_reject_ac8(client):
    claim_id = client.post("/api/claims", json=claim_body(), headers=ALICE).json()["id"]
    resp = client.patch(f"/api/claims/{claim_id}/reject", json={"comment": "No receipt"}, headers=CAROL)
    assert resp.status_code == 200
    assert resp.json()["status"] == "REJECTED"
    assert resp.json()["managerComment"] == "No receipt"


def test_reject_requires_comment_ac9(client):
    claim_id = client.post("/api/claims", json=claim_body(), headers=ALICE).json()["id"]
    for kwargs in [{}, {"json": {}}, {"json": {"comment": "  "}}]:
        resp = client.patch(f"/api/claims/{claim_id}/reject", headers=CAROL, **kwargs)
        assert resp.status_code == 422
        assert code(resp) == "COMMENT_REQUIRED"
    assert client.get(f"/api/claims/{claim_id}").json()["status"] == "SUBMITTED"


def test_decide_twice_conflict_ac10(client):
    claim_id = client.post("/api/claims", json=claim_body(), headers=ALICE).json()["id"]
    client.patch(f"/api/claims/{claim_id}/approve", headers=CAROL)
    for action, body in [("approve", None), ("reject", {"comment": "late"})]:
        resp = client.patch(f"/api/claims/{claim_id}/{action}", json=body, headers=CAROL)
        assert resp.status_code == 409
        assert code(resp) == "INVALID_STATE"


def test_decide_forbidden_ac11(client):
    claim_id = client.post("/api/claims", json=claim_body(), headers=ALICE).json()["id"]
    for headers in [BOB, ALICE]:
        resp = client.patch(f"/api/claims/{claim_id}/approve", headers=headers)
        assert resp.status_code == 403
        assert code(resp) == "FORBIDDEN"


def test_not_found_ac12(client):
    assert client.get("/api/claims/999").status_code == 404
    assert client.patch("/api/claims/999/approve", headers=CAROL).status_code == 404
    assert client.patch("/api/claims/999/reject", json={"comment": "x"}, headers=CAROL).status_code == 404


def test_get_and_list_filters(client):
    a = client.post("/api/claims", json=claim_body(), headers=ALICE).json()["id"]
    b = client.post(
        "/api/claims", json=claim_body(categoryId=SUPPLIES, amount=100), headers=BOB
    ).json()["id"]
    assert client.get(f"/api/claims/{a}").json()["id"] == a
    assert [c["id"] for c in client.get("/api/claims").json()] == [b, a]
    assert [c["id"] for c in client.get("/api/claims?employeeId=2").json()] == [a]
    assert [c["id"] for c in client.get(f"/api/claims?categoryId={SUPPLIES}").json()] == [b]
    client.patch(f"/api/claims/{a}/approve", headers=CAROL)
    pending = client.get("/api/claims?managerId=1&status=SUBMITTED").json()
    assert [c["id"] for c in pending] == [b]
    assert client.get(f"/api/claims?categoryId={MEALS}&status=APPROVED").json()[0]["id"] == a
