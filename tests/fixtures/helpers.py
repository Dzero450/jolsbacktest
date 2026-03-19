def assert_error_response(response, code: str, status: int) -> None:
    assert response.status_code == status
    body = response.json()
    assert body["code"] == code
    assert body["message"]
