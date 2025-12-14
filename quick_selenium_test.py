from selenium import webdriver
from selenium.webdriver.chrome.service import Service

# Selenium will find chromedriver via PATH
service = Service("chromedriver")
driver = webdriver.Chrome(service=service)

driver.get("https://www.google.com")
print(driver.title)  # Should print "Google"

driver.quit()
