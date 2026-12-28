"""Exercise both viewport layouts and every factory permutation with controlled playback timing."""
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

options=webdriver.ChromeOptions()
for flag in ['--headless','--no-sandbox','--disable-dev-shm-usage']:options.add_argument(flag)
url=(Path(__file__).resolve().parents[1]/'demo/listening-paths/index.html').as_uri()
with webdriver.Chrome(options=options,service=Service('/usr/bin/chromedriver')) as browser:
    js=browser.execute_script
    def button(label):
        return browser.find_element(By.XPATH,f"//button[normalize-space(.)='{label}' and not(@disabled)]")
    def click(label):button(label).click()
    def location(element):
        return js('const r=arguments[0].getBoundingClientRect();return [r.x+scrollX,r.y+scrollY,r.width,r.height]',element)
    def control_audio_clock():
        js("""window.Audio=class{constructor(url){window.clip=this;this.url=url;} play(){return Promise.resolve();} pause(){}};
              window.tones=[];const make=AudioContext.prototype.createOscillator;
              AudioContext.prototype.createOscillator=function(){const osc=make.call(this);
              const original=osc.start.bind(osc);osc.start=function(){tones.push(osc.type);original();};return osc;};""")
    for width,height in [(390,844),(1280,900)]:
        browser.set_window_size(width,height)
        browser.get(url);js('localStorage.clear()');browser.refresh()
        voice=Select(browser.find_element(By.ID,'voice'))
        assert voice.first_selected_option.get_attribute('value')=='sk_a'
        click('obliecť');click('Start learning')
        js("delete LESSONS.audio.voices.sk_a.speeds.normal.assets['obliecť']")
        click('Hear expression')
        assert 'unavailable' in browser.find_element(By.ID,'notice').text
        voice.select_by_value('lili');browser.refresh()
        assert Select(browser.find_element(By.ID,'voice')).first_selected_option.get_attribute('value')=='lili'
        click('otvoriť');click('Start learning');click('Practice with short sentences')
        while browser.find_elements(By.XPATH,"//button[.='Next phrase']"):click('Next phrase')
        click('Start assessment')
        control_audio_clock()
        ids=set()
        for index in range(5):
            item=js("""const a=JSON.parse(localStorage.getItem('slovak-paths-'+LESSONS.progressVersion)).active;
                return LESSONS.plans[a.pi].groups[a.gi].items.find(e=>e.id===a.item)""")
            ids.add(item['id'])
            click('Show prompt text')
            panel=button('Hide prompt text').find_element(By.XPATH,'following-sibling::div[1]')
            assert panel.text.splitlines()==['Statement: '+item['statement'],'Question: '+item['question']]
            assert 'Model answer:' not in browser.find_element(By.ID,'view').text
            click('Hide prompt text')
            control=button('Áno.')
            before=location(control)
            click('Play prompt');js('clip.onended()');js('clip.onended()')
            assert before==location(control),(width,before,location(control))
            count=js('return tones.length')
            if index==2:
                browser.find_element(By.CSS_SELECTOR,'input[aria-label="Your Slovak answer"]').send_keys('neviem posúdiť\n')
                assert js('return tones.length')==count
                assert 'Unassessed' in browser.find_element(By.CSS_SELECTOR,'.result').text
            else:
                if index==4:js("const el=document.getElementById('feedback-sound');el.click()")
                choose=item['answer'] if index%2==0 else ('Nie.' if item['answer']=='Áno.' else 'Áno.')
                click(choose)
                assert js('return tones.length')==count+int(index!=4)
                if index!=4:assert js('return tones.at(-1)')==('sine' if index%2==0 else 'triangle')
            assert before==location(control)
            assert 'Unaided 0/5' in browser.find_element(By.CSS_SELECTOR,'.coverage').text
            if index<4:
                browser.refresh()
                assert 'Your answer:' not in browser.find_element(By.ID,'view').text
                browser.find_element(By.CSS_SELECTOR,'button[aria-label="Continue learning: otvoriť"]').click()
                control_audio_clock()
        assert len(ids)==5 and 'control' in ids
        assert 'Attempts 5' in browser.find_element(By.CSS_SELECTOR,'.coverage').text
        click('Repeat the current group')
        control_audio_clock()
        response=button('Hear the model answer')
        before=location(response)
        click('Play prompt');js('clip.onended()');js('clip.onended()')
        response.click()
        assert before==location(response)
        click('Correct')
        progress=browser.find_element(By.CSS_SELECTOR,'.coverage').text
        assert 'Attempts 6' in progress and 'Seen 5/5' in progress and 'Unaided 1/5' in progress
        print(f'{width}×{height}: all five transcripts, answer states, layout, feedback sounds and preferences passed.')
