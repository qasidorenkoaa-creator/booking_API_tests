import requests
from constant import BASE_URL


class TestBookings:

    def test_create_booking(self, auth_session, booking_data):
        response = auth_session.post(f"{BASE_URL}/booking", json=booking_data)
        assert response.status_code == 200, "Ошибка при создании брони!"

        response_json = response.json()
        assert response_json["booking"]["firstname"] == booking_data["firstname"], "Не верное имя гостя!"
        assert response_json["booking"]["totalprice"] == booking_data["totalprice"], (
            "Не верная стоимость брони!"
        )

    def test_get_booking(self, auth_session, created_booking, booking_data):
        booking_id, original_data = created_booking

        response = auth_session.get(f"{BASE_URL}/booking/{booking_id}")
        assert response.status_code == 200, "Бронь не найдена!"

        response_json = response.json()
        assert response_json["firstname"] == original_data["firstname"], "Имя не совпадает с заданным"
        assert response_json["lastname"] == original_data["lastname"], "Фамилия не совпадает с заданной"
        assert response_json['totalprice'] == original_data['totalprice'], "Цена не совпадает с заданной"
        assert response_json["depositpaid"] == original_data["depositpaid"], "Депозит не оплачен!"
        assert response_json['bookingdates']['checkin'] == original_data['bookingdates']['checkin'], (
            "Дата заезда не совпадает"
        )
        assert response_json['bookingdates']['checkout'] == original_data['bookingdates']['checkout'], (
            "Дата выезда не совпадает"
        )
        assert response_json["additionalneeds"] == original_data["additionalneeds"], (
            "Дополнительные нужны не совпадают с заданными"
        )

    def test_deleted_booking(self, auth_session, created_booking):
        booking_id, _ = created_booking

        response = auth_session.delete(f"{BASE_URL}/booking/{booking_id}")
        assert response.status_code == 201, f"Ошибка при удалении брони с ID {booking_id}"

        response = auth_session.get(f"{BASE_URL}/booking/{booking_id}")
        assert response.status_code == 404, "Бронь не удалена!"

    def test_get_all_bookings(self):
        response = requests.get(f"{BASE_URL}/booking")
        assert response.status_code == 200, "Ошибка получения списка бронирований"
        assert isinstance(response.json(), list), "Ошибка получения списка бронирований: ответ не является списком"

    def test_get_all_bookings_have_id(self):
        response = requests.get(f"{BASE_URL}/booking")
        assert response.status_code == 200, "Ошибка получения списка бронирований"
        assert isinstance(response.json(), list), "Ошибка получения списка бронирований: ответ не является списком"
        for item in response.json():
            assert "bookingid" in item, "В элементе списка нет bookingid"

    def test_get_all_bookings_after_create(self, auth_session, booking_data):
        auth_session.post(f"{BASE_URL}/booking", json=booking_data)

        response = requests.get(f"{BASE_URL}/booking")
        assert response.status_code == 200, "Ошибка получения списка бронирований после создания"
        assert len(response.json()) > 0, "Список бронирований пуст"

    def test_put_booking(self, auth_session, created_booking):
        booking_id, _ = created_booking
        updated_data = {
            "firstname": "Updated",
            "lastname": "User",
            "totalprice": 777,
            "depositpaid": False,
            "bookingdates": {
                "checkin": "2026-01-01",
                "checkout": "2026-01-10"
            },
            "additionalneeds": "Dinner"
        }

        response = auth_session.put(f"{BASE_URL}/booking/{booking_id}", json=updated_data)
        assert response.status_code == 200, "Ошибка обновления бронирования!"

        response_json = response.json()
        assert response_json["firstname"] == "Updated", "Ошибка обновления бронирования: имя не обновилось"
        assert response_json["lastname"] == "User", "Ошибка обновления бронирования: фамилия не обновилась"
        assert response_json["totalprice"] == 777, "Ошибка обновления бронирования: цена не обновилась"
        assert response_json["depositpaid"] is False, (
            "Ошибка обновления бронирования: статус депозита не обновился"
        )
        assert response_json["bookingdates"]["checkin"] == "2026-01-01", (
            "Ошибка обновления бронирования: дата заезда не обновилась"
        )
        assert response_json["bookingdates"]["checkout"] == "2026-01-10", (
            "Ошибка обновления бронирования: дата выезда не обновилась"
        )
        assert response_json["additionalneeds"] == "Dinner", (
            "Ошибка обновления бронирования: дополнительные требования не обновились"
        )

    def test_put_without_auth(self, booking_data):
        response = requests.post(f"{BASE_URL}/booking", json=booking_data)
        booking_id = response.json()["bookingid"]

        response = requests.put(f"{BASE_URL}/booking/{booking_id}", json=booking_data)
        assert response.status_code in [401, 403], (
            "Ошибка безопасности: PUT без авторизации оказался доступен"
        )

    def test_put_invalid_body(self, auth_session, created_booking):
        booking_id, _ = created_booking
        invalid_data = {"firstname": "Broken"}

        response = auth_session.put(f"{BASE_URL}/booking/{booking_id}", json=invalid_data)
        assert response.status_code in [400, 500], "Ошибка валидации: PUT принял некорректное тело запроса"

    def test_patch_booking(self, auth_session, created_booking):
        booking_id, _ = created_booking
        response = auth_session.patch(f"{BASE_URL}/booking/{booking_id}", json={"firstname": "PatchedName"})

        assert response.status_code == 200, "Ошибка частичного обновления"
        assert response.json()["firstname"] == "PatchedName", "Ошибка частичного обновления: имя не изменилось"

    def test_patch_without_auth(self, booking_data):
        response = requests.post(f"{BASE_URL}/booking", json=booking_data)
        booking_id = response.json()["bookingid"]

        response = requests.patch(f"{BASE_URL}/booking/{booking_id}", json={"firstname": "Hacker"})
        assert response.status_code in [401, 403], "Ошибка безопасности: PATCH без авторизации оказался доступен"

    def test_patch_only_firstname(self, auth_session, created_booking):
        booking_id, original_data = created_booking

        auth_session.patch(f"{BASE_URL}/booking/{booking_id}", json={"firstname": "PATCHED"})

        response = auth_session.get(f"{BASE_URL}/booking/{booking_id}")

        response_json = response.json()
        assert response_json["firstname"] == "PATCHED", "Ошибка PATCH: имя не обновилось"
        assert response_json["lastname"] == original_data[
            "lastname"], "Ошибка PATCH: изменилось поле, которое не передавалось"

    def test_patch_non_existing_booking(self, auth_session):
        response = auth_session.patch(f"{BASE_URL}/booking/99999999", json={"firstname": "Ghost"})
        assert response.status_code in [404, 405], (
            "Ошибка обработки несуществующего ресурса: PATCH вернул некорректный статус"
        )
