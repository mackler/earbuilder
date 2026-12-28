"""Real-browser test. Run with python3; requires Selenium, Chromium and chromedriver."""
from pathlib import Path
import json,sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
root=Path(__file__).resolve().parents[1]
options=webdriver.ChromeOptions()
for arg in ['--headless','--no-sandbox','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required']:options.add_argument(arg)
d=webdriver.Chrome(options=options,service=Service('/usr/bin/chromedriver'))
def click(label):d.find_element(By.XPATH,f"//button[normalize-space(.)='{label}']").click()
def resume(lemma):d.find_element(By.CSS_SELECTOR,f'button[aria-label="Continue learning: {lemma}"]').click()
def view():return d.find_element(By.ID,'view').text
def play_prompt():
    # Simulated listener seeks through actual MP3s; the browser must still
    # dispatch both native ended events before the app accepts a response.
    d.execute_script("if(!window.__nativeAudio){window.__nativeAudio=Audio;window.Audio=function(url){return window.__clip=new window.__nativeAudio(url)}}")
    if db()['active']['mode']=='task-study':click('Go straight to assessment')
    if db()['active']['mode']=='question-study':
        while d.find_elements(By.XPATH,"//button[.='Next phrase']"):click('Next phrase')
        click('Start assessment')
    click('Play prompt')
    wait=WebDriverWait(d,10)
    for n in range(2):
        wait.until(lambda driver: driver.execute_script("return !!window.__clip && Number.isFinite(window.__clip.duration)"))
        old=d.execute_script("window.__clip.currentTime=Math.max(0,window.__clip.duration-.08);return window.__clip.src")
        if n==0:wait.until(lambda driver:driver.execute_script("return window.__clip.src")!=old)
    wait.until(lambda driver:db()['active'].get('completePrompt'))
def db():return d.execute_script("return JSON.parse(localStorage.getItem('slovak-paths-'+window.LESSONS.progressVersion))")
try:
    d.get((root/'demo/listening-paths/index.html').as_uri())
    click('obliecť');click('Start learning')
    from selenium.webdriver.support.ui import Select
    voice=Select(d.find_element(By.ID,'voice'))
    assert voice.first_selected_option.get_attribute('value')=='sk_a'
    d.execute_script("window.__voiceAudio=Audio;window.Audio=function(url){return window.__sample=new window.__voiceAudio(url)}")
    click('Hear expression')
    assert '/media/regulus/' in d.execute_script('return window.__sample.src')
    slow=d.find_element(By.CSS_SELECTOR,'#speeds input[value=slow]')
    assert slow.is_enabled()
    slow.click()
    expected=d.execute_script("return LESSONS.audio.voices.sk_a.speeds.slow.assets[LESSONS.plans[0].form]")
    assert d.execute_script("return window.__sample.src").endswith(expected)
    voice.select_by_value('lili')
    d.refresh();assert Select(d.find_element(By.ID,'voice')).first_selected_option.get_attribute('value')=='lili'
    resume('obliecť')
    d.find_element(By.CSS_SELECTOR,'#speeds input[value=normal]').click()
    d.execute_script("if(window.__voiceAudio)window.Audio=window.__voiceAudio")
    d.execute_script("window.__nativeAudio=Audio;window.Audio=function(url){return window.__clip=new window.__nativeAudio(url)}")
    def check_clip(side):
        matched=d.execute_script("""
          const data=window.LESSONS,state=JSON.parse(localStorage.getItem('slovak-paths-'+data.progressVersion));
          const step=data.plans[state.active.pi].steps[state.active.step];
          const expected=step[arguments[0]];
          return [window.__clip.src.endsWith('/'+data.audio.speeds[state.speed].assets[expected]),
                  window.__clip.playbackRate,expected];
        """,side)
        assert matched[:2]==[True,1],matched
        return matched[2]
    click('Hear expression')
    for speed in ['careful','slow','normal']:
        d.find_element(By.CSS_SELECTOR,f'#speeds input[value="{speed}"]').click()
        check_clip('text')
    click('Show meaning')
    click('Expand expression')
    assert d.find_element(By.ID,'study-meaning').text=='to get dressed'
    click('Hear contrast')
    assert d.find_element(By.ID,'study-meaning').text=='to get undressed'
    click('Hide meaning');click('Shorter expression')
    click('Choose the matching picture')
    assert 'Which sequence shows the named clothing action?' in d.find_element(By.ID,'view').text
    for _ in range(4):
        click('Hear expression')
        WebDriverWait(d,10).until(lambda _: db()['active'].get('heard'))
        d.find_elements(By.CSS_SELECTOR,'button:has(img)')[0].click()
        feedback=d.find_element(By.ID,'view').text
        assert 'Correct answer:' in feedback and 'Your answer:' in feedback
        if d.find_elements(By.XPATH,"//button[.='Next example']"):click('Next example')
    assert 'Picture practice complete.' in d.find_element(By.ID,'view').text
    d.refresh();assert 'Your choice' not in view()
    resume('obliecť')
    assert 'Preparation · expression 1 of' in view() and 'Your choice' not in view()
    d.execute_script("localStorage.clear()");d.refresh();click('obliecť');click('Start learning')
    d.execute_script("window.__nativeAudio=Audio;window.Audio=function(url){return window.__clip=new window.__nativeAudio(url)}")
    Select(d.find_element(By.ID,'voice')).select_by_value('lili')
    click('Show Slovak')
    for _ in range(3):
        click('Expand expression');click('Hear expression')
        assert d.find_element(By.ID,'study-transcript').text==check_clip('text')
    click('Hear contrast')
    assert d.find_element(By.ID,'study-transcript').text==check_clip('contrast')
    click('Hide Slovak')
    assert not d.find_element(By.ID,'study-transcript').is_displayed()
    click('My vocabulary');click('pod');click('Start learning');click('Choose the matching picture')
    assert len(d.find_elements(By.CSS_SELECTOR,'button:has(img)'))==2
    click('My vocabulary');click('otvoriť');click('Start learning');click('Practice with short sentences')
    play_prompt()
    expected=d.execute_script("let a=JSON.parse(localStorage.getItem('slovak-paths-'+LESSONS.progressVersion)).active;return LESSONS.plans[a.pi].groups[a.gi].items.find(x=>x.id===a.item).answer")
    click(expected)
    assert db()['active']['feedback'].startswith('Correct.')
    d.refresh()
    assert 'Your answer: '+expected not in view()
    resume('otvoriť')
    play_prompt()
    d.find_element(By.CSS_SELECTOR,'input[aria-label="Your Slovak answer"]').send_keys('moja odpoveď\n')
    assert 'moja odpoveď' in d.find_element(By.ID,'view').text
    d.refresh()
    assert 'moja odpoveď' not in view()
    d.get((root/'demo/mixed-deck/index.html').as_uri())
    driver=d.find_element(By.CSS_SELECTOR,'[data-question^="Ktorý muž"]')
    driver.find_element(By.CSS_SELECTOR,'button').click()
    assert 'Your answer:' in driver.find_element(By.CSS_SELECTOR,'[role=status]').text
    shirt=d.find_element(By.CSS_SELECTOR,'[data-key="Nie."]')
    shirt.find_element(By.CSS_SELECTOR,'button[data-answer="Nie."]').click()
    assert 'Correct.' in shirt.find_element(By.CSS_SELECTOR,'[role=status]').text
    d.get((root/'demo/listening-paths/index.html').as_uri())
    d.execute_script("localStorage.clear()");d.refresh()
    assert Select(d.find_element(By.ID,'voice')).first_selected_option.get_attribute('value')=='sk_a'
    d.execute_script("const Native=Audio;window.Audio=function(url){return window.__clip=new Native(url)}")
    for path in ('pod','otvoriť'):
        click(path);click('Start learning');click('Hear expression')
        for rate in ('normal','slow','careful'):
            d.find_element(By.CSS_SELECTOR,f'#speeds input[value={rate}]').click()
            WebDriverWait(d,10).until(lambda driver:driver.execute_script('return window.__clip.duration>0'))
            assert '/regulus/' in d.execute_script('return window.__clip.src')
        click('My vocabulary')
    print('Voice playback, complete sequence selection, spatial choices, yes/no and persistent written feedback passed.')
finally:d.quit()
