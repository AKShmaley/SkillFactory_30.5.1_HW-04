
import pytest
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ===== PAGE OBJECT =====
class PetListPage:
    def __init__(self, driver):
        self.driver = driver
        # Явные ожидания (Explicit waits) в Page Object для элементов таблицы
        self.pets_count_locator = (By.XPATH, "//div[@class='.col-sm-4 left']")
        self.pet_rows_locator = (By.CSS_SELECTOR, "div#all_my_pets table.table.table-hover tbody tr")

        # Неявные ожидания (Implicit waits)
        # Для демонстрации нужно раскомментировать:
        #self.driver.implicitly_wait(5)  # Включить неявные ожидания на 5 секунд

        # Селекторы для элементов внутри каждой строки таблицы (карточки питомца)
        self.pet_image_locator = (By.CSS_SELECTOR, "img")
        self.pet_name_locator = (By.XPATH, "./td[1]")
        self.pet_breed_locator = (By.XPATH, "./td[2]")
        self.pet_age_locator = (By.XPATH, "./td[3]")

    def get_pets_count(self):
        """Extract pets count from total text (Explicit Wait)"""
        element = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(self.pets_count_locator)
        )
        text = element.text
        match = re.search(r"Total pets: (\d+)", text)

        if match:
            return int(match.group(1))
        else:
            raise ValueError(f"Can't find total pets from: {text}")


    def get_pet_rows(self):
        """Get all rows with pets (Explicit Wait)"""
        return WebDriverWait(self.driver, 10).until(
            EC.presence_of_all_elements_located(self.pet_rows_locator)
        )

    def get_pet_image_src(self, row):
        """Get image src from row (Implicit Wait or find_element)"""
        try:
            # Если использовать неявные ожидания:
            image = row.find_element(*self.pet_image_locator)
            # Если не использовать неявные ожидания:
            #image = WebDriverWait(row, 3).until(EC.presence_of_element_located(self.pet_image_locator))
            return image.get_attribute("src")
        except Exception:
            return None # No image founded

    def get_pet_name(self, row):
        """Get name from row (Implicit Wait or find_element)"""
        # Если использовать неявные ожидания:
        return row.find_element(*self.pet_name_locator).text.strip()
        # Если не использовать неявные ожидания:
        #return WebDriverWait(row, 3).until(EC.presence_of_element_located(self.pet_name_locator)).text.strip()


    def get_pet_breed(self, row):
        """Get breed from row (Implicit Wait or find_element)"""
        # Если использовать неявные ожидания:
        return row.find_element(*self.pet_breed_locator).text.strip()
        # Если не использовать неявные ожидания:
        #return WebDriverWait(row, 3).until(EC.presence_of_element_located(self.pet_breed_locator)).text.strip()

    def get_pet_age(self, row):
        """Get age from row (Implicit Wait or find_element)"""
        # Если использовать неявные ожидания:
        return row.find_element(*self.pet_age_locator).text.strip()
        # Если не использовать неявные ожидания:
        #return WebDriverWait(row, 3).until(EC.presence_of_element_located(self.pet_age_locator)).text.strip()


# ===== FIXTURE =====
@pytest.fixture(autouse=True)
def driver():
    driver = webdriver.Chrome()

    # Явное ожидание загрузки страницы логина
    driver.get('https://petfriends.skillfactory.ru/login')
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, 'email'))
    )
    driver.find_element(By.ID, 'email').send_keys('shmaley_gudok@mail.ru')
    driver.find_element(By.ID, 'pass').send_keys('aS@456775')

    # Явное ожидание нажатия кнопки логина
    WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[type="submit"]'))
    ).click()

    # Явное ожидание заголовка "PetFriends"
    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element((By.TAG_NAME, 'h1'), "PetFriends")
    )
    assert driver.find_element(By.TAG_NAME, 'h1').text == "PetFriends"

    # Явное ожидание перехода на страницу "My Pets"
    WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CLASS_NAME, 'nav-link'))
    ).click()

    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, 'all_my_pets'))
    )

    yield driver
    driver.quit()

# ===== TESTS =====

def test_check_pets_users(driver):
    """1. Проверка: Присутствуют все питомцы."""
    pet_list_page = PetListPage(driver)
    pets_number = pet_list_page.get_pets_count()
    rows_pets = pet_list_page.get_pet_rows()
    assert pets_number == len(rows_pets), f"Ожидаемое количество питомцев: {pets_number}, Фактическое количество: {len(rows_pets)}"

def test_photos_of_users_pets(driver):
    """2. Проверка: Хотя бы у половины питомцев есть фото."""
    pet_list_page = PetListPage(driver)
    rows_pets = pet_list_page.get_pet_rows()
    total_pets = len(rows_pets)
    photo_count = 0

    for row in rows_pets:
        image_src = pet_list_page.get_pet_image_src(row)
        if image_src and image_src.strip():  # Check if image source exists and is not empty
            photo_count += 1

    assert photo_count >= total_pets / 2, f"У {photo_count} питомцев есть фото, что меньше половины от {total_pets}"

def test_name_age_breed(driver):
    """3. Проверка: У всех питомцев есть имя, возраст и порода."""
    pet_list_page = PetListPage(driver)
    rows_pets = pet_list_page.get_pet_rows()

    for row in rows_pets:
        name = pet_list_page.get_pet_name(row)
        breed = pet_list_page.get_pet_breed(row)
        age = pet_list_page.get_pet_age(row)

        assert name, "У питомца отсутствует имя"
        assert breed, "У питомца отсутствует порода"
        assert age, "У питомца отсутствует возраст"

def test_unique_names(driver):
    """4. Проверка: У всех питомцев разные имена."""
    pet_list_page = PetListPage(driver)
    rows_pets = pet_list_page.get_pet_rows()
    names = [pet_list_page.get_pet_name(row) for row in rows_pets]
    assert len(names) == len(set(names)), "Имена питомцев не уникальны"

def test_no_duplicate_pets(driver):
    """5. Проверка: В списке нет повторяющихся питомцев (Сложное задание)."""
    pet_list_page = PetListPage(driver)
    rows_pets = pet_list_page.get_pet_rows()
    pet_data = []

    for row in rows_pets:
        name = pet_list_page.get_pet_name(row)
        breed = pet_list_page.get_pet_breed(row)
        age = pet_list_page.get_pet_age(row)
        pet_data.append((name, breed, age))

    assert len(pet_data) == len(set(pet_data)), "В списке есть повторяющиеся питомцы (по имени, породе и возрасту)"
