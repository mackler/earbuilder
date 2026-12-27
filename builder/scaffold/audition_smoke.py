"""Exercise both audition voices, speed selection, independent scores and persistence."""
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

options=webdriver.ChromeOptions()
for arg in ['--headless','--no-sandbox','--disable-dev-shm-usage']:options.add_argument(arg)
driver=webdriver.Chrome(options=options,service=Service('/usr/bin/chromedriver'))
try:
    page=Path(__file__).resolve().parents[1]/'demo/speech-comparison/index.html'
    driver.get(page.as_uri())
    assert len(driver.find_elements(By.CSS_SELECTOR,'section'))==12
    for mode in ['normal','slow','words']:
        Select(driver.find_element(By.ID,'delivery')).select_by_value(mode)
        assert driver.execute_script("return [...document.querySelectorAll('section')].every(s=>s.querySelectorAll(':scope > p > audio').length===2)")
        for audio in driver.find_elements(By.CSS_SELECTOR,'section:nth-of-type(6) > p > audio'):
            duration=driver.execute_async_script("""
              const [audio,done]=arguments;
              audio.onloadedmetadata=()=>done(audio.duration);audio.onerror=()=>done(-1);audio.load()
            """,audio)
            assert duration>0
    fields=driver.find_elements(By.CSS_SELECTOR,'section:first-child select')
    Select(fields[0]).select_by_index(3)
    Select(fields[4]).select_by_index(4)
    driver.refresh()
    Select(driver.find_element(By.ID,'delivery')).select_by_value('words')
    fields=driver.find_elements(By.CSS_SELECTOR,'section:first-child select')
    assert Select(fields[0]).first_selected_option.text.startswith('3')
    assert Select(fields[4]).first_selected_option.text.startswith('4')
    print('12 paired expressions, three deliveries, two independently saved ratings and local audio playback passed.')
finally:driver.quit()
