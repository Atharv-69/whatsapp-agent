import pytest
import io

def test_knowledge_ingestion_and_retrieval(client):
    reg_resp = client.post("/api/v1/auth/register", json={
        "email": "gymowner@urbanfit.com",
        "password": "password123",
        "full_name": "Rohan Deshmukh",
        "business_name": "UrbanFit Studio",
        "business_type_key": "gym"
    })
    token = reg_resp.json()["access_token"]
    biz_id = reg_resp.json()["business"]["id"]

    # 1. Manual Knowledge Ingestion
    doc_resp = client.post(
        "/api/v1/knowledge/sources",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "source_type": "manual",
            "title": "Facility Rules and Steam Room",
            "content": "Our steam room operates daily from 7:00 AM to 11:00 AM and 5:00 PM to 9:00 PM. Lockers and showers are complimentary for all annual members.",
            "priority": 1
        }
    )
    assert doc_resp.status_code == 200
    source_id = doc_resp.json()["id"]

    # 2. Text File Upload -> enters pending_review state
    txt_content = b"Personal Training: Certified trainers cost Rs 4000 per month for 12 sessions."
    file_payload = {
        "file": ("personal_training.txt", io.BytesIO(txt_content), "text/plain")
    }
    upload_resp = client.post(
        "/api/v1/knowledge/sources/upload",
        headers={"Authorization": f"Bearer {token}"},
        files=file_payload
    )
    assert upload_resp.status_code == 200
    uploaded_source = upload_resp.json()
    assert uploaded_source["approval_status"] == "pending_review"

    # 3. Approve uploaded source
    approve_resp = client.post(
        f"/api/v1/knowledge/sources/{uploaded_source['id']}/approve",
        headers={"Authorization": f"Bearer {token}"},
        json={"approval_status": "approved", "is_active": True}
    )
    assert approve_resp.status_code == 200
    assert approve_resp.json()["approval_status"] == "approved"

    # 4. Interactive Sandbox Query using the newly ingested knowledge
    chat_resp = client.post(
        "/api/v1/testing-sandbox/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"message": "What are the steam room timings?"}
    )
    assert chat_resp.status_code == 200
    chat_data = chat_resp.json()
    assert "steam room" in chat_data["response"].lower() or "7:00 am" in chat_data["response"].lower()
