import pytest
from api.users_api import _validate_full_name

@pytest.fixture
def valid_data():
    valid_data = {}

class Test_api_positive():
    def test_api_user1_positive(self):
        check_error = _validate_full_name("Фамилия Имя Отчество")
        assert check_error == None
    def test_api_user2_positive(self):
        check_error = _validate_full_name("Фамилия Имя")
        assert check_error == None


class Test_api_negative():
    def test_api_negative_user1(self):
        check_error = _validate_full_name(" ")
        assert check_error == 'Поле ФИО обязательно к заполнению'

    def test_api_negative_user2(self):
        check_error = _validate_full_name("Фамилия Имя Отчество2")
        assert check_error == 'Поле ФИО не может содержать цифры'

    def test_api_negative_user3(self):
        check_error = _validate_full_name("Фамилия И Отчество")
        assert check_error != None


class Test_api_boundary():
    def test_api_boundary_user1(self):
        check_error = _validate_full_name("")
        assert check_error == 'Поле ФИО обязательно к заполнению'

    def test_api_boundary_user2(self):
        check_error = _validate_full_name("Фамилия Имя Отчество Фамилия Имя Отчество")
        assert check_error == 'Поле ФИО не может содержать больше 4х слов'

    def test_api_boundary_user3(self):
        check_error = _validate_full_name("Фамилия")
        assert check_error == 'Поле ФИО не может содержать меньше 2х слов'