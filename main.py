import time

from flask import Flask, render_template, request, redirect
import csv
import os
import requests
from werkzeug.utils import secure_filename
import selenium_dolphin as dolphin
from selenium.webdriver.chrome.options import Options
from selenium_dolphin import DolphinAPI
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select


app = Flask(__name__)



@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        uploaded_file = request.files['file']
        profiles = ['203502181', '202221837','239192395','239192811']
        if not uploaded_file:
            return "No file selected"
        # Securely concatenate app.root_path with the sanitized filename
        filename = secure_filename(uploaded_file.filename)
        file_path = os.path.join(app.root_path, filename)

        uploaded_file.save(file_path)

        with open(file_path, 'r') as file:
            reader = csv.DictReader(file)

            # Assuming 'Firstname' is the header you want to access
            firstnameheader = 'Firstname'
            lastnameheader = 'Lastname'
            emailheader = 'email'
            passwordheader = 'password'
            emailpasswordheader = 'emailpassword'

            for row in reader:
                fullname = row["fullname"]
                username = row["username"]
                password = row["password"]
                email = row["email"]
                day = row["day"]
                month = row["month"]
                year = row["year"]
                name_parts = fullname.split()
                firstname = name_parts[0]
                lastname = ' '.join(name_parts[1:])
                proxy = row["proxy"]
                # Split the proxy string into variables
                host, proxyport, plogin, ppassword = proxy.split(':')
                api = DolphinAPI(api_key='eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9.eyJhdWQiOiIxIiwianRpIjoiN2U5ZTg3NDJlMjcwYzU5ZmRjYTdhZTJhZTFiMThkZGZmZjNiYTA1MDNiMDk2NjgxYTRkN2YxMzQ4MjkxMDM3MzRmNjZiNTUzNDY3Zjk4MjAiLCJpYXQiOjE3MDQ4OTI5MzMuNzM4MTI2LCJuYmYiOjE3MDQ4OTI5MzMuNzM4MTI4LCJleHAiOjE3MDc0ODQ5MzMuNzI4OTMsInN1YiI6IjIzOTc1NDQiLCJzY29wZXMiOltdfQ.Q0odLieDi12iSjAobAb6Qapt1viqh5lcV3TLl4i4dcoHdirYKWrOdSHMNFmSjSd7iNMRIdy7vq38Z_8ESSMUnqL8BJPs95WC9b5DPACbew-lRjdhwYEfv0ZyZPNVz98Ec1W4KFwB8kwOPLvbQLZs2D8Ef_r3SPkqeLtOGFrLatmSdr-lSoADb0-hlVg5EX5ZbXEd')
                fingerprint = api.generate_fingerprint(platform='windows')
                data = api.fingerprint_to_profile(name='my profile', fingerprint=fingerprint)
                re = api.create_profile(data)
                id = re['browserProfileId']
                data.update({'proxy': {
                    'name': host+ ':' + proxyport,
                    'host': host,
                    'port': proxyport,
                    'type': 'http',
                    'login': plogin,
                    'password':ppassword
                }})
                print(id)
                time.sleep(10)
                response = dolphin.run_profile(id)
                print(response)
                port = response['automation']['port']
                options = Options()
                options.add_argument("--start-maximized")
                driver = dolphin.get_driver(options=options, port=port)
                try:
                    create_insta(username, fullname, password, email, driver, day, year, month)
                    time.sleep(5)
                    driver.quit()
                    print("closing profile")
                    time.sleep(5)
                    dolphin.close_profile(id)
                    dele = api.delete_profiles(ids=[id])
                    print(dele)
                except Exception as e:
                    print(f"An error occurred: {e}")
                    driver.quit()
                    print("closing profile")
                    time.sleep(5)
                    dolphin.close_profile(id)
                    dele = api.delete_profiles(ids=[id])
                    print(dele)
                    continue


    return render_template('index.html')


def create_insta(username, fullname, password, email,driver, day, year, month):
    driver.get("https://www.instagram.com/")
    time.sleep(5)
    driver.get("https://www.instagram.com/accounts/emailsignup/")
    #dired = driver.find_element(By.CLASS_NAME, "x1i10hfl xjbqb8w x6umtig x1b1mbwd xaqea5y xav7gou x9f619 x1ypdohk xt0psk2 xe8uvvx xdj266r x11i5rnm xat24cr x1mh8g0r xexx8yu x4uap5 x18d9i69 xkhd6sd x16tdsg8 x1hl2dhg xggy1nq x1a2a7pz _a6hd")
    #dired.click()
    emails = WebDriverWait(driver, 20).until(EC.element_to_be_clickable((By.NAME, "emailOrPhone")))
    full_name = WebDriverWait(driver, 20).until(EC.element_to_be_clickable((By.NAME, "fullName")))
    pass_word = WebDriverWait(driver, 20).until(EC.element_to_be_clickable((By.NAME, "password")))
    user_name = WebDriverWait(driver, 20).until(EC.element_to_be_clickable((By.NAME, "username")))

    user_name.send_keys(username)
    time.sleep(2)
    full_name.send_keys(fullname)
    time.sleep(2)
    pass_word.send_keys(password)
    time.sleep(2)
    emails.send_keys(email)
    driver.find_element(By.XPATH, "//button[@type='submit']").click()

    stag = driver.find_element(By.TAG_NAME, "select")
    wait = WebDriverWait(driver, 10)
    select = Select(stag)
    print("tag selected ")
    month_select = wait.until(EC.presence_of_element_located((By.XPATH, '//select[@title="Month:"]')))
    print("month done")
    month_select = Select(driver.find_element(By.XPATH, '//select[@title="Month:"]'))
    day_select = Select(driver.find_element(By.XPATH,'//select[@title="Day:"]'))
    year_select = Select(driver.find_element(By.XPATH,'//select[@title="Year:"]'))
    print("everythingis selected")
    day_select.select_by_value(str(day))
    month_select.select_by_value(str(month))
    year_select.select_by_value(str(year))
    time.sleep(2)
    next_button = wait.until(EC.presence_of_element_located((By.XPATH, '/html/body/div[2]/div/div/div[2]/div/div/div[1]/section/main/div/div/div[1]/div/div[6]/button')))
    next_button.click()
    time.sleep(2)
    driver.switch_to.new_window('tab')
    time.sleep(1)
    driver.get("https://outlook.live.com/mail/0/inbox")
    uname = driver.find_element(By.ID, "i0116")
    uname.send_keys(email)
    next = driver.find_element(By.ID, "idSIButton9")
    next.click()
    pword = driver.find_element(By.ID, "i0118")
    pword.send_keys(password)
    next = driver.find_element(By.ID, "idSIButton9")
    next.click()
    next = driver.find_element(By.ID, "idSIButton9")
    next.click()
    confirmation_code_element = driver.find_element_by_xpath('//div[@aria-label="Select a conversation"]//span[contains(text(), " is your Instagram code")]')
    # Extract the text content of the element
    confirmation_code_sentence = confirmation_code_element.text
    # Extract the confirmation code from the sentence
    confirmation_code = confirmation_code_sentence.split()[-2]
    time.sleep(1)
    driver.switch_to.window(driver.window_handles[0])
    time.sleep(5)
    confirmation_code_input = driver.find_element(By.CSS_SELECTOR,'input[name="confirmation_code"]')  # Replace with the correct selector
    confirmation_code_input.send_keys(confirmation_code)
    driver.find_element(By.XPATH, "//button[@type='submit']").click()

if __name__ == '__main__':
    app.run(debug=True)
