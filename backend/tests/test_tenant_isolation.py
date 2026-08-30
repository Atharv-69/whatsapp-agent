import pytest

def test_tenant_isolation_enforcement(client):
    # Create Business A (Restaurant)
    res_a = client.post("/api/v1/auth/register", json={
        "email": "owner@spiceroute.com",
        "password": "password123",
        "full_name": "Chef Sanjeev",
        "business_name": "Spice Route Restaurant",
        "business_type_key": "restaurant"
    })
    token_a = res_a.json()["access_token"]
    biz_a_id = res_a.json()["business"]["id"]

    # Create Business B (Real Estate)
    res_b = client.post("/api/v1/auth/register", json={
        "email": "owner@primehomes.com",
        "password": "password123",
        "full_name": "Rajesh Sharma",
        "business_name": "Prime Realty Estates",
        "business_type_key": "real_estate"
    })
    token_b = res_b.json()["access_token"]
    biz_b_id = res_b.json()["business"]["id"]

    # Business A creates an FAQ
    faq_a_resp = client.post(
        "/api/v1/knowledge/faqs",
        headers={"Authorization": f"Bearer {token_a}", "X-Business-ID": biz_a_id},
        json={
            "question": "What is your chef special dish?",
            "answer": "Our Butter Chicken and Dal Makhani are legendary.",
            "category": "Menu"
        }
    )
    assert faq_a_resp.status_code == 200

    # Business B attempts to list FAQs with Business A's header or access Business A data
    # 1. Business B queries its own FAQs -> must NOT see Business A's FAQ
    faqs_b = client.get("/api/v1/knowledge/faqs", headers={"Authorization": f"Bearer {token_b}", "X-Business-ID": biz_b_id}).json()
    assert not any("Butter Chicken" in f["answer"] for f in faqs_b)

    # 2. Business B attempts to query using Business A's X-Business-ID -> must be 403 FORBIDDEN
    forbidden_resp = client.get(
        "/api/v1/knowledge/faqs",
        headers={"Authorization": f"Bearer {token_b}", "X-Business-ID": biz_a_id}
    )
    assert forbidden_resp.status_code == 403
