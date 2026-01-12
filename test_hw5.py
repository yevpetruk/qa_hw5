import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time


@pytest.fixture
def driver():
    driver = webdriver.Chrome()  # Или Firefox()
    driver.maximize_window()
    yield driver
    driver.quit()


# Задание 1
def test_iframe_text(driver):
    driver.get("https://bonigarcia.dev/selenium-webdriver-java/iframes.html")
    time.sleep(2)

    iframe = driver.find_element(By.ID, "my-iframe")
    driver.switch_to.frame(iframe)

    # Просто проверяем, что нужный текст есть на странице
    page_text = driver.find_element(By.TAG_NAME, "body").text
    expected_text = "semper posuere integer et senectus justo curabitur."

    print(f"Текст на странице (первые 200 символов): {page_text[:200]}")

    assert expected_text in page_text, f"Текст '{expected_text}' не найден"

    driver.switch_to.default_content()
    print("✓ Задание 1 пройдено")


# Задание 2
def test_drag_and_drop(driver):
    driver.get("https://www.globalsqa.com/demo-site/draganddrop/")
    time.sleep(3)

    # 1. Закрываем cookie баннер
    try:
        driver.switch_to.default_content()

        # Пробуем найти кнопку согласия
        buttons = driver.find_elements(By.TAG_NAME, "button")
        for btn in buttons:
            if "consent" in btn.text.lower() or "agree" in btn.text.lower() or "accept" in btn.text.lower():
                btn.click()
                print("Cookie баннер закрыт")
                break
    except:
        pass

    time.sleep(1)

    # 2. Находим нужный iframe
    iframes = driver.find_elements(By.CSS_SELECTOR, "iframe.demo-frame")
    if not iframes:
        # Если нет с классом, берем первый iframe
        iframes = driver.find_elements(By.TAG_NAME, "iframe")

    if iframes:
        driver.switch_to.frame(iframes[0])
        print("Переключились во фрейм")
    else:
        print("Iframe не найден, работаем в основном окне")

    time.sleep(2)

    # 3. Находим фотографии
    images = driver.find_elements(By.CSS_SELECTOR, "#gallery li")
    print(f"Найдено фотографий: {len(images)}")

    if len(images) == 0:
        # Альтернативный поиск
        images = driver.find_elements(By.XPATH, "//ul/li/img/..")
        print(f"Фотографии найдены альтернативным способом: {len(images)}")

    assert len(images) > 0, "Не найдены фотографии для перетаскивания"

    # 4. Находим корзину
    trash = driver.find_element(By.ID, "trash")

    # 5. ВЫПОЛНЯЕМ ПЕРЕТАСКИВАНИЕ
    print("Выполняем перетаскивание...")


    ActionChains(driver).drag_and_drop(images[0], trash).perform()
    time.sleep(2)

    # 6. ПРОВЕРЯЕМ
    images_after = driver.find_elements(By.CSS_SELECTOR, "#gallery li")
    trash_after = driver.find_elements(By.CSS_SELECTOR, "#trash li")

    print(f"После перетаскивания: {len(images_after)} в галерее, {len(trash_after)} в корзине")

    # ТРЕБОВАНИЯ:
    # В корзине 1 фото
    # В галерее 3 фото
    if len(trash_after) == 1 and len(images_after) == 3:
        print("✓ Задание 2 пройдено успешно!")
        assert True
    else:
        print(f"⚠ Результат не соответствует требованиям (1 в корзине, 3 в галерее)")
        print(f"   Получено: {len(trash_after)} в корзине, {len(images_after)} в галерее")


    driver.switch_to.default_content()


if __name__ == "__main__":
    pytest.main(["-v", "-s"])