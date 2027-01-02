"""Enter encountered forms, save a request, resume, and advance a complete lexical group."""
import argparse,json,shutil,subprocess,sys,tempfile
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

def after(d,name,label):
    """The buttons labelled label in the section of the plan heading name in the word overview: the plan's own."""
    return d.find_elements(By.XPATH,f"//h3[normalize-space(.)='{name}']/following-sibling::button[normalize-space(.)='{label}']"
                                    f"[preceding-sibling::h3[1][normalize-space(.)='{name}']]")

def open_assessment(page,d,plan_name,steps=None):
    """After a group's practice button: work through any question preparation into the listening assessment.

    Asserts that the stored active exercise is an admitted group of plan_name; returns the 'Next phrase' clicks.
    steps, if given, receives 'next', 'start' and 'assessment' in the order they happened.
    """
    steps=[] if steps is None else steps
    clicks=0
    while d.find_elements(By.XPATH,"//button[normalize-space(.)='Next phrase' and not(@disabled)]"):
        page.click('Next phrase');clicks+=1;steps.append('next')
    if d.find_elements(By.XPATH,"//button[normalize-space(.)='Start assessment' and not(@disabled)]"):
        page.click('Start assessment');steps.append('start')
    assert 'Listening assessment' in page.view(),page.view()
    steps.append('assessment')
    active=page.js("return JSON.parse(localStorage.getItem('slovak-paths-'+LESSONS.progressVersion)).active")
    plan=lessons(d)['plans'][active['pi']]
    assert plan['name']==plan_name,(plan['name'],plan_name)
    assert plan['groups'][active['gi']]['reviewed'],(plan_name,active)
    return clicks

# The word overview's label for each coverage status (an exhausted group is still waiting for review).
STATUS_LABELS={'admitted':'Admitted · ready to practise','awaiting-review':'Waiting for review','exhausted':'Waiting for review',
               'not-admitted':'Not admitted by review','uncovered':'Not covered'}

LEVEL_LABELS={'short':'Practice with short sentences','authentic':'Practice the published sentence'}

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
        assert STATUS_LABELS[r['status']] in e.text,(e.text,r['status'])
        if r['status']=='exhausted':assert 'assessment session limit reached' in e.text,e.text
        if r['status']!='admitted':assert r['reason'] and r['reason'] in e.text,(e.text,r['reason'])
        if r['status']=='uncovered':assert 'published sentence' not in e.text,e.text
    plans={p['name'] for p in lessons(d)['plans']}
    for r in rows:
        if r['status']=='uncovered':
            assert r['plan'] is None or r['plan'] not in plans
            continue
        if r['status']=='admitted':
            overview();after(d,r['plan'],'Practice with short sentences')[0].click()
            open_assessment(page,d,r['plan'])
        else:
            groups=next(p for p in lessons(d)['plans'] if p['name']==r['plan'])['groups']
            overview()
            if not any(g['reviewed'] for g in groups):
                # Authored material no review has admitted offers nothing to play (requirements Q1).
                for label in ('Start learning','Continue learning',*LEVEL_LABELS.values()):
                    assert after(d,r['plan'],label)==[],(r['plan'],label)
                assert 'Waiting for review' in page.view(),page.view()
                continue
            after(d,r['plan'],'Start learning')[0].click()
            assert 'Preparation' in page.view(),page.view()
            overview()
            group=next(g for g in groups if not g['reviewed'])
            after(d,r['plan'],LEVEL_LABELS[group['level']])[0].click()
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
    # The preparation branch: a retained shipped group whose assessment question needs preparation.
    page=Page(d);name='Starting operations'
    d.get((deck/'index.html').as_uri())
    short=next(g for g in next(p for p in lessons(d)['plans'] if p['name']==name)['groups'] if g['level']=='short')
    assert short['reviewed'] and short.get('questionPreparation'),'the shipped group no longer has admitted question preparation'
    page.enter('otvorili')
    d.find_element(By.XPATH,"//button[contains(.,'third person · plural · masculine animate')]").click()
    after(d,name,'Practice with short sentences')[0].click()
    steps=[]
    assert open_assessment(page,d,name,steps)>=1,steps
    assert steps.index('start')<steps.index('assessment'),steps
    print('pisat-infinitive: the retained shipped group reached its assessment through question preparation.')
    print('pisat-infinitive: five meanings with their statuses, reasons, bases and practice by status passed at 1280 and 375 px.')

def open_word_coverage(d,deck):
    """písať's word overview with its coverage of every form and its out-of-scope list opened."""
    page=Page(d)
    d.get((deck/'index.html').as_uri());page.enter('písať')
    d.find_element(By.CSS_SELECTOR,'details.word-coverage > summary').click()
    d.find_element(By.CSS_SELECTOR,'details.out-of-scope > summary').click()
    for summary in d.find_elements(By.CSS_SELECTOR,'details.unattested > summary'):summary.click()

def word_coverage_contained(d,width):
    """Every reason of the coverage of every form lies inside its entry, and the page does not scroll sideways."""
    # One script measures every entry, so that hundreds of entries take one round trip to the browser.
    outside=d.execute_script("""return [...document.querySelectorAll('.word-coverage-row')].flatMap(e=>{
        const box=e.getBoundingClientRect();
        return [...e.querySelectorAll('.word-coverage-reason')].map(r=>r.getBoundingClientRect()).filter(inner=>
          inner.left<box.left || inner.right>box.right+0.5 || inner.top<box.top || inner.bottom>box.bottom+0.5)
          .map(()=>e.textContent.slice(0,80));});""")
    assert outside==[],(width,outside[:3])
    assert d.execute_script('return document.querySelectorAll(".word-coverage-reason").length')>0,width
    assert d.execute_script('return document.documentElement.scrollWidth<=window.innerWidth'),width

def pisat_word(d,deck,tmp,given=False):
    """The coverage of every form of písať: each analysis per meaning in word order, and the out-of-scope forms."""
    if not given:
        deck=Path(tmp)/'pisat-deck'
        subprocess.run([sys.executable,str(root/'tests/fixtures/publish_deck.py'),str(deck)],check=True,stdout=subprocess.DEVNULL)
        print('pisat-word: fake-published deck')
    open_word_coverage(d,deck)
    coverage=lessons(d)['coverage']['písať']
    rows={(r['sense'],r['form'],r['tag']):r for r in coverage['rows']}
    sections=d.find_elements(By.CSS_SELECTOR,'.word-coverage .form-coverage')
    analyses=[(u['form'],t) for u in coverage['units'] for t in u['tags']]
    assert [(e.get_attribute('data-form'),e.get_attribute('data-tag')) for e in sections]==analyses,[e.text for e in sections]
    number={s['id']:s['number'] for s in coverage['senses']}
    for section,(form,tag) in zip(sections,analyses):
        shown=section.find_elements(By.CSS_SELECTOR,'.word-coverage-row')
        expected=[rows[(s['id'],form,tag)] for s in coverage['senses']]
        assert [(e.get_attribute('data-meaning'),e.get_attribute('data-status')) for e in shown]==\
            [(number[r['sense']],r['status']) for r in expected],(form,tag,[e.text for e in shown])
        for e,r in zip(shown,expected):
            assert STATUS_LABELS[r['status']] in e.text,(e.text,r['status'])
            if r['status']=='exhausted':assert 'assessment session limit reached' in e.text,e.text
            if r['status']!='admitted':assert r['reason'] in e.text,(e.text,r['reason'])
    infinitive=sections[analyses.index(('písať','VIe+'))].find_elements(By.CSS_SELECTOR,'.word-coverage-row')
    assert 'Waiting for review' in infinitive[0].text and 'assessment session limit reached' in infinitive[0].text,infinitive[0].text
    for form in ('píše','píšu'):
        for e in d.find_elements(By.CSS_SELECTOR,f".word-coverage .form-coverage[data-form='{form}'] .word-coverage-row"):
            assert 'Not covered' in e.text and 'not attempted' in e.text,e.text
    outside=d.find_elements(By.CSS_SELECTOR,'.out-of-scope .word-coverage-row')
    assert [(e.get_attribute('data-form'),e.get_attribute('data-tag')) for e in outside]==\
        [(o['form'],o['tag']) for o in coverage['outOfScope']],[e.text for e in outside]
    for width in (1280,375):
        d.set_window_size(width,900);open_word_coverage(d,deck);word_coverage_contained(d,width)
    # The worst case: 300 further out-of-scope forms and a 2,000-character reason without spaces.
    big=Path(tmp)/'pisat-word-large';shutil.copytree(deck,big)
    entries=json.loads((big/'coverage.json').read_text(encoding='utf-8'))
    entry=entries['písať']
    entry['outOfScope']+=[dict(form='forma%03d'%i,tag='VIe-',headword='písať',reason='synthetic out-of-scope form %d'%i) for i in range(300)]
    entry['rows'][0]['reason']='x'*2000
    if entry['rows'][0]['status']=='admitted':entry['rows'][0]['status']='not-admitted'
    (big/'coverage.json').write_text(json.dumps(entries,ensure_ascii=False),encoding='utf-8')
    subprocess.run([str(root/'vocab'),'--home',str(Path(tmp)/'refresh'),'sequence-refresh',str(big)],check=True,stdout=subprocess.DEVNULL)
    for width in (1280,375):
        d.set_window_size(width,900);open_word_coverage(d,big)
        assert len(d.find_elements(By.CSS_SELECTOR,'.out-of-scope .word-coverage-row'))==len(coverage['outOfScope'])+300
        word_coverage_contained(d,width)
    print('pisat-word: every analysis per meaning and the out-of-scope forms, with their reasons, passed at 1280 and 375 px,'
          ' also with 300 further out-of-scope forms and a 2,000-character reason.')

def pisat_shipped(d,deck,tmp):
    d.get((deck/'index.html').as_uri())
    if not [r for r in lessons(d).get('coverage',{}).get('písať',{}).get('rows',[]) if r['tag']=='VIe+']:
        print('pisat-shipped: skipped, no published material for písať');return
    rows=check_infinitive(d,deck)
    print('pisat-shipped: the shipped coverage of písať (%s) passed.'%', '.join(r['status'] for r in rows))

def pisat_negated(d,deck,tmp,given=False):
    """The negated infinitive nepísať is a form of písať with its own coverage, not an out-of-scope form."""
    if not given:
        deck=Path(tmp)/'pisat-deck'
        subprocess.run([sys.executable,str(root/'tests/fixtures/publish_deck.py'),str(deck)],check=True,stdout=subprocess.DEVNULL)
        print('pisat-negated: fake-published deck')
    open_word_coverage(d,deck)
    outside=[e for e in d.find_elements(By.CSS_SELECTOR,'.out-of-scope .word-coverage-row') if e.get_attribute('data-form')=='nepísať']
    assert outside==[],[e.text for e in outside]
    sections=d.find_elements(By.CSS_SELECTOR,".word-coverage .form-coverage[data-form='nepísať']")
    assert len(sections)==1,'no coverage section for nepísať'
    shown=sections[0].find_elements(By.CSS_SELECTOR,'.word-coverage-row')
    assert shown,'no coverage rows for nepísať'
    for e in shown:assert 'Not covered' in e.text and 'not attempted' in e.text,e.text
    print('pisat-negated: nepísať has its own coverage section, not an out-of-scope entry, passed.')

UNATTESTED_REASON='no published sentence found for this meaning'

def pisat_excluded(d,deck,tmp,given=False,large=None):
    """nepísať, for which no published sentence was found in any meaning, in the word page's excluded section."""
    if not given:
        deck=Path(tmp)/'pisat-excluded-deck';large=Path(tmp)/'pisat-excluded-large'
        subprocess.run([sys.executable,str(root/'tests/fixtures/publish_deck.py'),'--negated',str(deck)],check=True,stdout=subprocess.DEVNULL)
        subprocess.run([sys.executable,str(root/'tests/fixtures/excluded_stress.py'),str(deck),str(large)],check=True,stdout=subprocess.DEVNULL)
        print('pisat-excluded: fake-published deck and its stress variant')
    open_word_coverage(d,deck)
    coverage=lessons(d)['coverage']['písať']
    assert not d.find_elements(By.CSS_SELECTOR,".word-coverage .form-coverage[data-form='nepísať']"),'nepísať is in the main list'
    rows=d.find_elements(By.CSS_SELECTOR,'.unattested .word-coverage-row')
    assert len(rows)==len(coverage['senses']),[e.text for e in rows]
    for e in rows:
        assert (e.get_attribute('data-form'),e.get_attribute('data-status'))==('nepísať','unattested'),e.text
        assert UNATTESTED_REASON in e.text,e.text
    summary=d.find_element(By.CSS_SELECTOR,'details.unattested > summary').text
    assert summary.startswith('Excluded · no published sentence found · '),summary
    for width in (1280,375):
        d.set_window_size(width,900);open_word_coverage(d,deck);word_coverage_contained(d,width)
    if large is None:
        print('pisat-excluded: the excluded section passed at 1280 and 375 px; no stress deck given.')
        return
    for width in (1280,375):
        d.set_window_size(width,900);open_word_coverage(d,large)
        assert len(d.find_elements(By.CSS_SELECTOR,'.unattested .word-coverage-row'))==len(coverage['senses'])+300
        word_coverage_contained(d,width)
    print('pisat-excluded: the excluded section passed at 1280 and 375 px, also with 300 further excluded forms'
          ' and a 2,000-character reason.')

def progress_kept(d,deck,tmp,given=False):
    """History stored under the deck's previous revision resumes after a real --publish (producer to consumer)."""
    if not given:
        deck=Path(tmp)/'pisat-one'
        subprocess.run([sys.executable,str(root/'tests/fixtures/publish_deck.py'),str(deck),'--sense','3'],
                       check=True,stdout=subprocess.DEVNULL)
        print('progress-kept: fake-published deck')
    page=Page(d)
    d.get((deck/'index.html').as_uri())
    data=lessons(d)
    assert data.get('lineage'),'the published bundle has no lineage'
    previous=data['lineage'][0]
    name=next(p['name'] for p in data['plans'] if p.get('vocabulary',{}).get('lemma')=='otvoriť')
    pi=[x['name'] for x in previous['plans']].index(name)
    history=dict(events=[],rounds={},assisted=[],speed='normal',pause=3,threshold=2,seenSources=[],active=None,
                 bookmarks={str(pi):dict(pi=pi,mode='study',step=1)})
    d.execute_script("localStorage.setItem(arguments[0],arguments[1]);localStorage.removeItem(arguments[2]);",
                     'slovak-paths-'+previous['version'],json.dumps(history,ensure_ascii=False),
                     'slovak-paths-'+data['progressVersion'])
    d.refresh()
    d.find_element(By.XPATH,"//button[@aria-label='Continue learning: otvoriť']").click()
    assert 'expression 2 of' in page.view(),page.view()
    print('progress-kept: a bookmark stored under the previous deck revision resumed after publication passed.')

def legacy_progress_kept(d,deck,tmp,given=False):
    """History stored only under the legacy priorVersion key resumes after a real --publish (producer to consumer)."""
    if not given:
        deck=Path(tmp)/'pisat-one'
        subprocess.run([sys.executable,str(root/'tests/fixtures/publish_deck.py'),str(deck),'--sense','3'],
                       check=True,stdout=subprocess.DEVNULL)
        print('legacy-progress-kept: fake-published deck')
    sys.path.insert(0,str(root/'tests/fixtures'))
    import publish_deck
    base=publish_deck.baseline(Path(tmp)/'baseline')
    d.get((base/'index.html').as_uri())
    started=lessons(d)
    legacy=started.get('priorVersion')
    assert legacy,'the deck publication started from has no legacy history key (priorVersion)'
    name='Starting operations'
    i=[x['name'] for x in started['identity']].index(name)
    items=[x['id'] for x in started['plans'][i]['groups'][0]['items']]
    page=Page(d)
    d.get((deck/'index.html').as_uri())
    d.execute_script('localStorage.clear();')
    mark=dict(pi=i,mode='study',step=1)
    history=dict(events=[],rounds={'%d/0'%i:dict(number=1,remaining=items[1:])},assisted=[],speed='normal',pause=3,
                 threshold=2,seenSources=[],active=mark,bookmarks={str(i):mark})
    d.execute_script('localStorage.setItem(arguments[0],arguments[1]);','slovak-paths-'+legacy,
                     json.dumps(history,ensure_ascii=False))
    d.refresh()
    assert d.find_elements(By.XPATH,"//button[@aria-label='Continue learning: otvoriť']"),\
        'the vocabulary home offers no Continue learning: otvoriť'
    data=lessons(d)
    j=[x['name'] for x in data['identity']].index(name)
    saved=json.loads(d.execute_script('return localStorage.getItem(arguments[0])','slovak-paths-'+data['progressVersion']) or 'null')
    assert saved and saved['rounds'].get('%d/0'%j)==dict(number=1,remaining=items[1:]),saved
    assert saved['bookmarks'].get(str(j))==dict(pi=j,mode='study',step=1),saved
    d.find_element(By.XPATH,"//button[@aria-label='Continue learning: otvoriť']").click()
    assert 'expression 2 of' in page.view(),page.view()
    print('legacy-progress-kept: history stored only under the legacy key resumed after publication passed.')

FULL_STORAGE="""(()=>{const original=Storage.prototype.setItem;
Storage.prototype.setItem=function(key,value){
  if(String(value).length>1000)throw new DOMException('full','QuotaExceededError');
  return original.call(this,key,value);};})();"""

def history_unsaved(d,deck,tmp,given=False):
    """History carried over from the previous revision that the browser cannot store stays for the visit, with a warning."""
    if not given:
        deck=Path(tmp)/'pisat-one'
        subprocess.run([sys.executable,str(root/'tests/fixtures/publish_deck.py'),str(deck),'--sense','3'],
                       check=True,stdout=subprocess.DEVNULL)
        print('history-unsaved: fake-published deck')
    page=Page(d)
    d.get((deck/'index.html').as_uri())
    d.execute_script('localStorage.clear();')
    data=lessons(d)
    assert data.get('lineage'),'the published bundle has no lineage'
    previous=data['lineage'][0]
    name=next(p['name'] for p in data['plans'] if p.get('vocabulary',{}).get('lemma')=='otvoriť')
    pi=[x['name'] for x in previous['plans']].index(name)
    items=[x['id'] for x in next(p for p in data['plans'] if p['name']==name)['groups'][0]['items']]
    mark=dict(pi=pi,mode='study',step=1)
    events=[dict(type='presented',time='2026-12-01T00:00:00.000Z',pi=pi,gi=0,item=items[k%len(items)]) for k in range(100)]
    history=json.dumps(dict(events=events,rounds={},assisted=[],speed='normal',pause=3,threshold=2,seenSources=[],
                            active=None,bookmarks={str(pi):mark}),ensure_ascii=False)
    lineage,current='slovak-paths-'+previous['version'],'slovak-paths-'+data['progressVersion']
    d.execute_script('localStorage.setItem(arguments[0],arguments[1]);',lineage,history)
    assert len(d.execute_script('return localStorage.getItem(arguments[0])',lineage))>1000
    script=d.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument',{'source':FULL_STORAGE})['identifier']
    try:
        d.refresh()
        warning=d.find_element(By.ID,'history-warning')
        text='History could not be saved. Use Export learning history.'
        assert warning.is_displayed() and warning.text==text,(warning.is_displayed(),warning.text)
        assert d.find_elements(By.XPATH,"//button[@aria-label='Continue learning: otvoriť']"),\
            'the vocabulary home offers no Continue learning: otvoriť'
        d.find_element(By.XPATH,"//button[@aria-label='Continue learning: otvoriť']").click()
        assert 'expression 2 of' in page.view(),page.view()
        assert warning.is_displayed() and warning.text==text
        assert d.execute_script('return localStorage.getItem(arguments[0])',current) is None
        assert d.execute_script('return localStorage.getItem(arguments[0])',lineage)==history
        for width in (1280,375):
            d.set_window_size(width,900)
            right,inner,scroll=d.execute_script('''const r=document.getElementById('history-warning').getBoundingClientRect();
                return [r.left>=0?r.right:-1,innerWidth,document.documentElement.scrollWidth];''')
            assert 0<=right<=inner,(width,right,inner)
            assert scroll<=inner,(width,scroll,inner)
    finally:
        d.execute_cdp_cmd('Page.removeScriptToEvaluateOnNewDocument',{'identifier':script})
    print('history-unsaved: carried-over history kept for the visit with its save-failure warning, at 1280 and 375 px, passed.')

SCENARIOS={'otvorit':otvorit,'pisat-lookup':pisat_lookup,'pisat-infinitive':pisat_infinitive,'pisat-word':pisat_word,'pisat-negated':pisat_negated,'pisat-excluded':pisat_excluded,'pisat-shipped':pisat_shipped,
           'progress-kept':progress_kept,'legacy-progress-kept':legacy_progress_kept,'history-unsaved':history_unsaved}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--deck',type=Path,help='the built deck to open (default: the shipped deck; pisat-infinitive, pisat-word, pisat-negated, pisat-excluded, progress-kept, legacy-progress-kept and history-unsaved build their own)')
    parser.add_argument('--large-deck',type=Path,help='with --deck, the stress variant of it that pisat-excluded opens (tests/fixtures/excluded_stress.py)')
    parser.add_argument('--only',choices=sorted(SCENARIOS),help='run one scenario; all run without it')
    args=parser.parse_args(argv)
    for name,scenario in SCENARIOS.items():
        if args.only and name!=args.only:continue
        with tempfile.TemporaryDirectory() as tmp, browser(tmp) as d:
            deck=(args.deck or SHIPPED).resolve()
            if scenario is pisat_excluded:
                scenario(d,deck,tmp,given=args.deck is not None,large=args.large_deck.resolve() if args.large_deck else None)
            elif scenario in (pisat_infinitive,pisat_word,pisat_negated,progress_kept,legacy_progress_kept,history_unsaved):scenario(d,deck,tmp,given=args.deck is not None)
            else:scenario(d,deck,tmp)

if __name__=='__main__':main()
