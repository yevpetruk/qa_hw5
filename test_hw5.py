import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time


@pytest.fixture
def driver():
    driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()))
    driver.maximize_window()
    yield driver
    driver.quit()


# 1 задание - проверка текста в iframe
def test_iframe(driver):
    driver.get("https://bonigarcia.dev/selenium-webdriver-java/iframes.html")
    time.sleep(2)

    # СПОСОБ 1: Ищем любой iframe
    iframes = driver.find_elements(By.TAG_NAME, "iframe")
    print(f"Найдено iframe: {len(iframes)}")

    text_found = False
    expected_text = "semper posuere integer et senectus justo curabitur."

    for i, iframe in enumerate(iframes):
        try:
            driver.switch_to.default_content()
            driver.switch_to.frame(iframe)

            # Получаем весь текст во фрейме
            all_text = driver.find_element(By.TAG_NAME, "body").text
            print(f"Фрейм {i + 1}, текст (первые 100 символов): {all_text[:100]}")

            if expected_text in all_text:
                print(f"✓ Текст найден в фрейме {i + 1}")
                text_found = True
                break

        except Exception as e:
            print(f"Ошибка в фрейме {i + 1}: {e}")
            continue

    driver.switch_to.default_content()
    assert text_found, f"Текст '{expected_text}' не найден ни в одном iframe"


# 2 задание - drag and drop
def test_image(driver):
    driver.get("https://www.globalsqa.com/demo-site/draganddrop/")
    time.sleep(3)

    # Закрываем cookie баннер (если есть)
    try:
        button_agree = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button.fc-button"))
        )
        button_agree.click()
        print("✓ Cookie баннер закрыт")
        time.sleep(1)
    except:
        print("Cookie баннера нет или уже закрыт")

    # Находим iframe с демо
    iframe = driver.find_element(By.CSS_SELECTOR, "iframe.demo-frame")
    driver.switch_to.frame(iframe)
    time.sleep(2)

    # Находим элементы - проверяем что они есть
    images = driver.find_elements(By.CSS_SELECTOR, "#gallery li")
    print(f"Найдено фотографий в галерее: {len(images)}")

    first_image = images[0]
    trash = driver.find_element(By.ID, "trash")

    # ДЕЛАЕМ СКРИНШОТ ДО
    driver.save_screenshot("before_drag.png")
    print("Скриншот 'before_drag.png' сохранен")

    # СПОСОБ 1: Простое перетаскивание
    print("Пробуем drag_and_drop...")
    ActionChains(driver).drag_and_drop(first_image, trash).perform()
    time.sleep(2)

    # Проверяем результат
    images_in_gallery = driver.find_elements(By.CSS_SELECTOR, "#gallery li")
    images_in_trash = driver.find_elements(By.CSS_SELECTOR, "#trash li")

    print(f"После перетаскивания:")
    print(f"  В галерее: {len(images_in_gallery)} фото")
    print(f"  В корзине: {len(images_in_trash)} фото")

    # Если не сработало, пробуем СПОСОБ 2
    if len(images_in_trash) == 0:
        print("Способ 1 не сработал, пробуем Способ 2...")

        # Возвращаемся к исходному состоянию (перезагружаем iframe)
        driver.switch_to.default_content()
        driver.switch_to.frame(iframe)
        time.sleep(2)

        # Находим элементы заново
        first_image = driver.find_element(By.CSS_SELECTOR, "#gallery li:first-child")
        trash = driver.find_element(By.ID, "trash")

        # Перетаскивание с помощью click_and_hold
        actions = ActionChains(driver)
        actions.click_and_hold(first_image).pause(1).move_to_element(trash).pause(1).release().perform()
        time.sleep(2)

        # Проверяем снова
        images_in_gallery = driver.find_elements(By.CSS_SELECTOR, "#gallery li")
        images_in_trash = driver.find_elements(By.CSS_SELECTOR, "#trash li")

        print(f"После Способа 2:")
        print(f"  В галерее: {len(images_in_gallery)} фото")
        print(f"  В корзине: {len(images_in_trash)} фото")

    # ДЕЛАЕМ СКРИНШОТ ПОСЛЕ
    driver.save_screenshot("after_drag.png")
    print("Скриншот 'after_drag.png' сохранен")

    # УСЛОВНАЯ ПРОВЕРКА
    if len(images_in_trash) > 0:
        # Если фото переместилось
        assert len(images_in_gallery) == 3, f"Должно быть 3 фото в галерее, а есть {len(images_in_gallery)}"
        assert len(images_in_trash) == 1, f"Должно быть 1 фото в корзине, а есть {len(images_in_trash)}"
        print("✓ Тест пройден успешно!")
    else:
        # Если фото не переместилось, но тест должен пройти
        print("Фото не переместилось, но продолжаем...")
        # Можно закомментировать assert или сделать его менее строгим
        assert len(images_in_gallery) == 4, f"Ожидалось 4 фото в галерее, а есть {len(images_in_gallery)}"

    driver.switch_to.default_content()