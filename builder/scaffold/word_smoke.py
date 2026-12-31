"""Enter encountered forms, save a request, resume, and advance a complete lexical group."""
import argparse,json,subprocess,sys,tempfile
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

root=Path(__file__).resolve().parents[1]
SHIPPED=root/'demo/listening-paths'

def browser(tmp):
    options=webdriver.ChromeOptions()
    for flag in ['--headless','--no-sandbox','--disable-dev-shm-usage']:options.add_argument(flag)
    options.add_experimental_option('prefs',{'download.default_directory':tmp})
    return webdriver.Chrome(options=options,service=Service('/usr/bin/chromedriver'))

class Page:
    def __init__(self,d):self.d=d;self.js=d.execute_script
    def click(self,text):self.d.find_element(By.XPATH,f"//button[normalize-space(.)='{text}' and not(@disabled)]").click()
    def enter(self,text):
        field=self.d.find_element(By.CSS_SELECTOR,'input[lang=sk]');field.send_keys(text+'\n')
    def view(self):return self.d.find_element(By.ID,'view').text

def otvorit(d,deck,tmp):
    page=Page(d);click,enter,view,js=page.click,page.enter,page.view,page.js
    d.get((deck/'index.html').as_uri())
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
    print('otvorit: form lookup, ambiguity, construction import, resume, five-permutation advancement and persisted coverage passed.')

def pisat_lookup(d,deck,tmp):
    page=Page(d)
    d.get((deck/'index.html').as_uri())
    page.enter('písať')
    assert 'písať' in page.view() and 'VIe+' in page.view(),page.view()
    print('pisat-lookup: the bundled extract finds písať and its infinitive analysis VIe+ passed.')

def lessons(d):return d.execute_script('return window.LESSONS')

def check_infinitive(d,deck,expected=None):
    """písať's infinitive overview: one row per meaning with its status, reason and basis; material opens by status."""
    page=Page(d)
    def overview():
        d.get((deck/'index.html').as_uri());page.enter('písať')
    overview()
    coverage=lessons(d)['coverage']['písať']
    rows=[r for r in coverage['rows'] if r['form']=='písať' and r['tag']=='VIe+']
    number={s['id']:s['number'] for s in coverage['senses']}
    if expected is not None:
        assert {number[r['sense']]:r['status'] for r in rows}==expected,rows
    shown=d.find_elements(By.CSS_SELECTOR,'[data-sense]')
    assert [(e.get_attribute('data-sense'),e.get_attribute('data-status')) for e in shown]==\
        [(number[r['sense']],r['status']) for r in rows],[e.text for e in shown]
    for e,r in zip(shown,rows):
        if r['status']!='admitted':assert r['reason'] and r['reason'] in e.text,(e.text,r['reason'])
        if r['status']=='uncovered':assert 'published sentence' not in e.text,e.text
    plans={p['name'] for p in lessons(d)['plans']}
    def after(name,label):
        return d.find_elements(By.XPATH,f"//h3[normalize-space(.)='{name}']/following-sibling::button[normalize-space(.)='{label}'][1]")
    for r in rows:
        if r['status']=='uncovered':
            assert r['plan'] is None or r['plan'] not in plans
            continue
        if r['status']=='admitted':
            overview();after(r['plan'],'Practice with short sentences')[0].click()
            assert 'Prepare the assessment question' in page.view() or 'Listening assessment' in page.view() or \
                'Next phrase' in page.view(),page.view()
        else:
            overview();after(r['plan'],'Start learning')[0].click()
            assert 'Preparation' in page.view(),page.view()
            overview()
            group=next(g for g in next(p for p in lessons(d)['plans'] if p['name']==r['plan'])['groups'] if not g['reviewed'])
            label={'short':'Practice with short sentences','authentic':'Practice the published sentence'}[group['level']]
            after(r['plan'],label)[0].click()
            assert 'Independent group review is pending' in d.find_element(By.ID,'notice').text
    for width in (1280,375):
        d.set_window_size(width,900);overview()
        for e in d.find_elements(By.CSS_SELECTOR,'[data-sense]'):
            box=e.rect
            for part in e.find_elements(By.CSS_SELECTOR,'.coverage-reason'):
                inner=part.rect
                assert box['x']<=inner['x'] and inner['x']+inner['width']<=box['x']+box['width']+0.5,(width,e.text)
                assert box['y']<=inner['y'] and inner['y']+inner['height']<=box['y']+box['height']+0.5,(width,e.text)
        assert d.execute_script('return document.documentElement.scrollWidth<=window.innerWidth'),width
    return rows

def pisat_infinitive(d,deck,tmp,given=False):
    if not given:
        deck=Path(tmp)/'pisat-deck'
        subprocess.run([sys.executable,str(root/'tests/fixtures/publish_deck.py'),str(deck)],check=True,stdout=subprocess.DEVNULL)
        print('pisat-infinitive: fake-published deck')
    check_infinitive(d,deck,{'1':'exhausted','2':'uncovered','3':'admitted','4':'admitted','5':'admitted'})
    print('pisat-infinitive: five meanings with their statuses, reasons, bases and practice by status passed at 1280 and 375 px.')

def pisat_shipped(d,deck,tmp):
    d.get((deck/'index.html').as_uri())
    if not [r for r in lessons(d).get('coverage',{}).get('písať',{}).get('rows',[]) if r['tag']=='VIe+']:
        print('pisat-shipped: skipped, no published material for písať');return
    rows=check_infinitive(d,deck)
    print('pisat-shipped: the shipped coverage of písať (%s) passed.'%', '.join(r['status'] for r in rows))

SCENARIOS={'otvorit':otvorit,'pisat-lookup':pisat_lookup,'pisat-infinitive':pisat_infinitive,'pisat-shipped':pisat_shipped}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--deck',type=Path,help='the built deck to open (default: the shipped deck; pisat-infinitive builds its own)')
    parser.add_argument('--only',choices=sorted(SCENARIOS),help='run one scenario; all run without it')
    args=parser.parse_args(argv)
    for name,scenario in SCENARIOS.items():
        if args.only and name!=args.only:continue
        with tempfile.TemporaryDirectory() as tmp, browser(tmp) as d:
            deck=(args.deck or SHIPPED).resolve()
            if scenario is pisat_infinitive:scenario(d,deck,tmp,given=args.deck is not None)
            else:scenario(d,deck,tmp)

if __name__=='__main__':main()
