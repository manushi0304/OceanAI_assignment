import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --- FIX 1: Add Missing Imports ---
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# Initialize WebDriver
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

try:
    # --- FIX 2: Point to Local HTML File ---
    # This ensures it opens the file on YOUR computer, not a fake website
    file_path = os.path.abspath("assets/checkout.html")
    driver.get(f"file:///{file_path}")

    wait = WebDriverWait(driver, 10)

    # Add items to cart
    # We wait for the button to be clickable to be safe
    mouse_btn = wait.until(EC.element_to_be_clickable((By.ID, "add-mouse")))
    mouse_btn.click()
    
    keyboard_btn = driver.find_element(By.ID, "add-keyboard")
    keyboard_btn.click()

    # --- FIX 3: Get the Initial Price CORRECTLY ---
    # After adding items ($50 + $100), the total should be $150.
    # We must grab the text and remove the "$" sign to do math.
    total_element = driver.find_element(By.ID, "total-price")
    
    # Simple helper to get number from "$150.00" string
    def get_price():
        return float(total_element.text.replace("$", ""))

    initial_total = get_price()
    print(f"Initial Total (before coupon): ${initial_total}")

    # Apply discount code
    coupon_input = driver.find_element(By.ID, "discount-code")
    coupon_input.send_keys("SAVE15")
    
    apply_btn = driver.find_element(By.ID, "apply-coupon")
    apply_btn.click()

    # --- FIX 4: Robust Wait for Price Change ---
    # We expect the price to drop. We wait until the text in the element
    # is NOT equal to the old price anymore.
    wait.until(lambda d: get_price() != initial_total)

    # Verify the calculation
    final_total = get_price()
    expected_total = initial_total * 0.85 # 15% off
    
    print(f"Final Total (after coupon): ${final_total}")

    assert final_total == expected_total, f"Test Failed: Expected ${expected_total}, but got ${final_total}"
    print("Test Passed: Price reduced by exactly 15%!")

except Exception as e:
    print(f"Test Failed: {e}")

finally:
    driver.quit()