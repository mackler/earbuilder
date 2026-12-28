"""Enter encountered forms, save a request, resume, and advance a complete lexical group."""
import json,subprocess,tempfile
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    options=webdriver.ChromeOptions()
    for flag in ['--headless','--no-sandbox','--disable-dev-shm-usage']:options.add_argument(flag)
    options.add_experimental_option('prefs',{'download.default_directory':tmp})
    with webdriver.Chrome(options=options,service=Service('/usr/bin/chromedriver')) as d:
        js=d.execute_script
        def click(text):d.find_element(By.XPATH,f"//button[normalize-space(.)='{text}' and not(@disabled)]").click()
        def enter(text):
            field=d.find_element(By.CSS_SELECTOR,'input[lang=sk]');field.send_keys(text+'\n')
        def view():return d.find_element(By.ID,'view').text
        d.get((root/'demo/listening-paths/index.html').as_uri())
        enter('rukami');assert 'ruka' in view() and 'SSfp7' in view() and 'instrumental case' in view()
        click('My vocabulary');enter('otvoríme');assert 'No exercise sequence' in view()
        click('Request learning material')
        path=Path(tmp)/'word-request.json'
        WebDriverWait(d,5).until(lambda _:path.exists())
        cmd=[str(root/'vocab'),'--home',str(Path(tmp)/'private'),'request-file',str(path)]
        packet=json.loads(subprocess.check_output(cmd))
        assert packet['lemma']=='otvoriť' and packet['form']=='otvoríme'
        assert json.loads(subprocess.check_output(cmd))['id']==packet['id']
        click('My vocabulary');enter('otvorili')
        assert 'Choose the intended analysis' in view()
        d.find_element(By.XPATH,"//button[contains(.,'third person · plural · masculine animate')]").click()
        click('Start learning');click('Expand expression');click('Word overview');click('Continue learning')
        assert 'expression 2 of' in view()
        click('Practice with short sentences')
        while d.find_elements(By.XPATH,"//button[.='Next phrase']"):click('Next phrase')
        click('Start assessment')
        js('window.Audio=class{constructor(){window.clip=this;}play(){return Promise.resolve()}pause(){}}')
        for i in range(5):
            click('Play prompt');js('clip.onended();clip.onended()')
            answer=js("""const a=JSON.parse(localStorage.getItem('slovak-paths-'+LESSONS.progressVersion)).active;
                return LESSONS.plans[a.pi].groups[a.gi].items.find(e=>e.id===a.item).answer""")
            click(answer)
            if i<4:click('Attempt the next exercise')
        assert 'Level completed' in view()
        click('Continue to a more difficult level');assert 'Prepare the assessment question' in view() or 'Listening assessment' in view()
        click('Word overview');assert 'level completed' in view()
        d.refresh();assert 'Look up word' in view()
        click('otvoriť');assert 'level completed' in view()
        click('My vocabulary');assert 'ruka' in view()
        print('Form lookup, ambiguity, construction import, resume, five-permutation advancement and persisted coverage passed.')
