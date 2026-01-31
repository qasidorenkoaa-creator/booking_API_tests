import pytest
import requests
from faker import Faker
from constant import BASE_URL

faker = Faker()

@pytest.fixture(scope="session")
def auth_session():
    session = requests.Session()

    auth_response = session.post(f"{BASE_URL}/auth", json = {"username" : "admin", "password" : "password123"})
    assert auth_response.status_code == 200, "Ошибка авторизации!"

    token = auth_response.json().get("token")
    assert token is not None, "В ответе отсутствует токен!"

    session.headers.update({
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Cookie": f"token={token}"
    })
    return session

@pytest.fixture()
def booking_data():
    return {
        "firstname" : faker.first_name(),
        "lastname" : faker.last_name(),
        "totalprice" : faker.random_int(min=100, max=100000),
        "depositpaid" : True,
        "bookingdates" : {
            "checkin" : "2025-12-01",
            "checkout" : "2025-12-20"
        },
        "additionalneeds" : "Breakfast"
        }
@pytest.fixture()
def created_booking(auth_session, booking_data):
    created_booking = auth_session.post(f"{BASE_URL}/booking", json=booking_data)
    booking_id = created_booking.json()["bookingid"]
    return booking_id, booking_data




