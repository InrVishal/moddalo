from selenium import webdriver
from selenium.webdriver.common.by import By
import time

options = webdriver.ChromeOptions()
options.add_argument('--headless=new')
try:
    driver = webdriver.Chrome(options=options)
    driver.get('http://localhost:8000/checkin.html')
    time.sleep(1)

    print("Clicking Check-In button...")
    btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Save Check-In')]")
    btn.click()
    
    time.sleep(2)
    
    logs = driver.get_log('browser')
    for log in logs:
        print(f"[{log['level']}] {log['message']}")

    driver.quit()
except Exception as e:
    print('Exception:', e)
