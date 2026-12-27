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
def db():return d.execute_script("return JSON.parse(localStorage.getItem('slovak-paths-'+window.LESSONS.version))")
try:
    d.get((root/'demo/listening-paths/index.html').as_uri())
    click('Getting dressed')
    from selenium.webdriver.support.ui import Select
    voice=Select(d.find_element(By.ID,'voice'))
    voice.select_by_value('sk_a')
    d.execute_script("window.__voiceAudio=Audio;window.Audio=function(url){return window.__sample=new window.__voiceAudio(url)}")
    click('Hear expression')
    assert '/media/regulus/' in d.execute_script('return window.__sample.src')
    slow=d.find_element(By.CSS_SELECTOR,'#speeds input[value=slow]')
    assert slow.is_enabled()
    slow.click()
    expected=d.execute_script("return LESSONS.audio.voices.sk_a.speeds.slow.assets[LESSONS.plans[0].form]")
    assert d.execute_script("return window.__sample.src").endswith(expected)
    voice.select_by_value('lili')
    d.find_element(By.CSS_SELECTOR,'#speeds input[value=normal]').click()
    d.execute_script("window.Audio=window.__voiceAudio")
    d.execute_script("window.__nativeAudio=Audio;window.Audio=function(url){return window.__clip=new window.__nativeAudio(url)}")
    def check_clip(side):
        matched=d.execute_script("""
          const data=window.LESSONS,state=JSON.parse(localStorage.getItem('slovak-paths-'+data.version));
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
    click('Practice the published sentence')
    click('Right panel');assert 'Try again' in d.find_element(By.ID,'notice').text
    click('Left panel');click('The coat’s colour')
    assert len(db()['knownTasks'])==2
    click('Next phrase');click('Next phrase')
    assert 'Is the person in the picture doing that?' in d.find_element(By.ID,'view').text
    click('Start assessment')
    assert d.find_element(By.TAG_NAME,'h2').text=='Listening assessment'
    play_prompt()
    entry=d.find_element(By.CSS_SELECTOR,'input[aria-label="Your Slovak answer"]')
    expected=d.execute_script("let a=JSON.parse(localStorage.getItem('slovak-paths-'+LESSONS.version)).active;return LESSONS.plans[a.pi].groups[a.gi].items.find(x=>x.id===a.item).answer")
    entry.send_keys(expected+'\n')
    assert db()['active']['mode']=='decision' and db()['active']['feedback'].startswith('Correct.')
    d.execute_script("localStorage.clear()");d.refresh();click('Getting dressed')
    d.execute_script("window.__nativeAudio=Audio;window.Audio=function(url){return window.__clip=new window.__nativeAudio(url)}")
    click('Show Slovak')
    for _ in range(3):
        click('Expand expression');click('Hear expression')
        assert d.find_element(By.ID,'study-transcript').text==check_clip('text')
    click('Hear contrast')
    assert d.find_element(By.ID,'study-transcript').text==check_clip('contrast')
    click('Hide Slovak')
    assert not d.find_element(By.ID,'study-transcript').is_displayed()
    click('Practice with short sentences')
    assert d.find_element(By.ID,'notice').text==''
    play_prompt();d.find_element(By.TAG_NAME,'summary').click()
    click('Focus phrase');click('Hear the model answer');click('Correct')
    assert any(e.get('evidence')=='Assisted' for e in db()['events'] if e['type']=='result')
    click('Continue practice');pending=db()['active']['item'];d.refresh();assert db()['active']['item']==pending
    for _ in range(11):
        play_prompt();click('Hear the model answer');click('Correct');click('Continue practice')
    assert len({e['item'] for e in db()['events'] if e['type']=='result'})==12
    # A sound difficulty on a lexical trial should lead back to its target form.
    play_prompt()
    while db()['active']['item'].startswith('control'):
        click('Hear the model answer');click('Correct');click('Continue practice');play_prompt()
    click('Hear the model answer')
    from selenium.webdriver.support.ui import Select
    Select(d.find_element(By.CSS_SELECTOR,'section select')).select_by_value('Sound');click('Incorrect')
    assert db()['active']['nextMode']=='study';click('Hear shorter material')
    assert db()['active']['step']==0
    click('Practice with short sentences')
    # Replay the WHOLE remaining round, then one fresh unaided round if needed.
    # The earlier simulated miss remains recorded; do not clear it to force a pass.
    for _ in range(24):
        play_prompt();click('Hear the model answer');click('Correct')
        if db()['active']['reason'].startswith('The complete group was heard'):break
        click('Continue practice')
    assert db()['active']['nextStep']==1 and db()['active']['nextMode']=='group'
    events=db()['events']
    if len(sys.argv)>1:
        Path(sys.argv[1]).write_text(json.dumps(dict(version=d.execute_script('return window.LESSONS.version'),**db())))
    print(json.dumps(dict(simulated=True,first_round_items=12,distinct_items=12,assistance_logged=True,
             decisions=[e['decision'] for e in events if e['type']=='decision'],retreated_to='isolated expression',advanced_to='authentic group')))
finally:d.quit()
