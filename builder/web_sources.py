"""Published Slovak web sources for authoring (ADR-009), cached with provenance.

WebCache is the only I/O boundary for the sites. Every other function here is
pure. Cached text lives under the store, never in the repository.
"""
import datetime
import http.client
import json
import os
import re
import tempfile
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from utf8_text import encodable, unencodable_path

import sources

USER_AGENT = 'earbuilder personal authoring (non-commercial, single user)'


@dataclass(frozen=True)
class Permitted:
    terms_url: str
    summary: str


@dataclass(frozen=True)
class Forbidden:
    terms_url: str
    reason: str


# One terms decision per host, from the implementer's reading on 2026-12-28.
AUTOMATION = {
    'slovnik.juls.savba.sk': Forbidden(
        'https://slovnik.juls.savba.sk/robots.txt',
        "robots.txt says 'Disallow: /*?*' with 'Crawl-delay: 60', which covers every dictionary query, "
        "and the portal answers non-browser clients with a JavaScript check ('Testing the reasonability "
        "of your browser'); copy meanings by hand with --senses"),
    'bonito.korpus.sk': Forbidden(
        'https://korpus.juls.savba.sk/webinterface.html',
        "robots.txt says 'Disallow: /run_guest.cgi', the public query interface of the Slovak National "
        "Corpus, whose terms each user agrees to by hand before searching"),
    'korpus.juls.savba.sk': Forbidden(
        'https://korpus.juls.savba.sk/webinterface.html',
        'the corpus is searched through bonito.korpus.sk, whose robots.txt disallows the public query interface'),
}
UNKNOWN_HOST = Forbidden('', 'no recorded terms decision')
DICTIONARY_EDITION = 'Krátky slovník slovenského jazyka 4, JÚĽŠ SAV (slovnik.juls.savba.sk)'
GLOSS_LIMIT = 80


@dataclass(frozen=True)
class SourceSentence:
    id: str
    text: str
    category: str
    acquisition: str
    edition: str
    locator: str
    retrieved: str
    terms: str
    sense_id: object


@dataclass(frozen=True)
class Sense:
    id: str
    number: str
    gloss: str
    phrases: tuple
    examples: tuple


@dataclass(frozen=True)
class Fetched:
    url: str
    body: str
    retrieved: str
    terms: str


@dataclass(frozen=True)
class Unavailable:
    url: str
    reason: str


def source_sentence(text, category, acquisition, edition, locator, retrieved, terms, sense_id):
    """A sentence whose id is the key of every field except its retrieval date."""
    ident = sources.key(dict(text=text, category=category, acquisition=acquisition, edition=edition,
                             locator=locator, terms=terms, sense_id=sense_id))
    return SourceSentence(ident, text, category, acquisition, edition, locator, retrieved, terms, sense_id)


def short_gloss(gloss):
    return gloss if len(gloss) <= GLOSS_LIMIT else gloss[:GLOSS_LIMIT - 1] + '…'


def terms_text(policy):
    return policy.summary + ' (' + policy.terms_url + ')'


def robots_allows(robots_body, url):
    parser = urllib.robotparser.RobotFileParser()
    parser.parse(robots_body.splitlines())
    return parser.can_fetch(USER_AGENT, url)


def robots_url(url):
    parts = urllib.parse.urlsplit(url)
    return parts.scheme + '://' + parts.netloc + '/robots.txt'


ROBOTS_DISALLOW_ALL = 'User-agent: *\nDisallow: /\n'


def http_error_outcome(code, missing_ok):
    """What an HTTP error status means: 'redirect', 'allowing robots', 'disallowing robots' or 'unavailable'.

    Redirects are never followed, because their target's terms and robots.txt
    were not checked. For robots.txt (missing_ok) RFC 9309 applies: 401/403
    disallow everything, another 4xx means no rules, and 5xx is unreachable.
    """
    if 300 <= code < 400:
        return 'redirect'
    if missing_ok and code in (401, 403):
        return 'disallowing robots'
    if missing_ok and 400 <= code < 500:
        return 'allowing robots'
    return 'unavailable'


def fixture_name(url):
    return sha256(url.encode()).hexdigest()[:24]


def record_fetched(value):
    """The Fetched a cached record holds, or None when its shape is not a record's
    or any of its text cannot be encoded as UTF-8."""
    if not isinstance(value, dict) or unencodable_path(value) is not None:
        return None
    terms = value.get('terms')
    if not all(isinstance(value.get(k), str) for k in ('url', 'body', 'retrieved')) or not isinstance(terms, dict) \
            or not all(isinstance(terms.get(k), str) for k in ('url', 'summary')):
        return None
    return Fetched(value['url'], value['body'], value['retrieved'],
                   terms_text(Permitted(terms['url'], terms['summary'])))


def fetched_record(url, body, retrieved, policy):
    """The record kept for a fetched body, with its provenance."""
    return dict(url=url, retrieved=retrieved, terms=dict(url=policy.terms_url, summary=policy.summary),
                sha256=sha256(body.encode()).hexdigest(), body=body)


def _remove_partial(part):
    """Remove a temporary file that was created; the reason suffix if that fails, else ''."""
    if part is None:
        return ''
    try:
        Path(part).unlink(missing_ok=True)
        return ''
    except OSError as error:
        return '; could not remove the partial file ' + part + ': ' + str(error)


class WebCache:
    """The single I/O boundary for the web sources.

    It keeps the time of the last request per host, the one piece of mutable
    state here, because the rate limit is a property of the running process.
    """

    def __init__(self, directory, opener, clock, sleep, automation=AUTOMATION, min_interval=2.0):
        self.directory = Path(directory)
        self.opener = opener
        self.clock = clock
        self.sleep = sleep
        self.automation = automation
        self.min_interval = min_interval
        self.last = {}

    def policy(self, url):
        return self.automation.get(urllib.parse.urlsplit(url).hostname, UNKNOWN_HOST)

    def record_path(self, url):
        return self.directory / (fixture_name(url) + '.json')

    def cached(self, url):
        """The cached record of url, or None for a miss; an unreadable or malformed record is a miss."""
        path = self.record_path(url)
        try:
            value = json.loads(path.read_bytes().decode('utf-8'))
        except (OSError, UnicodeDecodeError, ValueError):
            return None
        return record_fetched(value)

    def write_record(self, url, record):
        """Write the record atomically; None on success, or the reason it could not be kept."""
        part = None
        try:
            self.directory.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=self.directory, delete=False,
                                             suffix='.part') as out:
                part = out.name
                json.dump(record, out, ensure_ascii=False)
            os.replace(part, self.record_path(url))
            return None
        except (OSError, ValueError) as error:
            return 'could not cache the record: ' + str(error) + _remove_partial(part)

    def wait(self, host):
        if host in self.last:
            remaining = self.min_interval - (self.clock() - self.last[host])
            if remaining > 0:
                self.sleep(remaining)
        self.last[host] = self.clock()

    def fetch(self, url, policy, missing_ok=False):
        self.wait(urllib.parse.urlsplit(url).hostname)
        try:
            with self.opener(urllib.request.Request(url, headers={'User-Agent': USER_AGENT}), timeout=60) as response:
                body = response.read().decode('utf-8', errors='replace')
        except urllib.error.HTTPError as error:
            outcome = http_error_outcome(error.code, missing_ok)
            if outcome == 'redirect':
                location = error.headers.get('Location') if error.headers is not None else None
                return Unavailable(url, 'redirect to ' + (location or 'an unnamed location') + ' not followed')
            if outcome == 'unavailable':
                return Unavailable(url, 'HTTP error: ' + str(error))
            body = ROBOTS_DISALLOW_ALL if outcome == 'disallowing robots' else ''
        except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError) as error:
            return Unavailable(url, 'network error: ' + str(error))
        retrieved = datetime.datetime.fromtimestamp(self.clock(), datetime.timezone.utc).date().isoformat()
        failure = self.write_record(url, fetched_record(url, body, retrieved, policy))
        if failure:
            return Unavailable(url, failure)
        return Fetched(url, body, retrieved, terms_text(policy))

    def get(self, url):
        policy = self.policy(url)
        if isinstance(policy, Forbidden):
            return Unavailable(url, 'terms forbid automated access: ' + policy.reason)
        hit = self.cached(url)
        if hit:
            return hit
        robots = self.cached(robots_url(url)) or self.fetch(robots_url(url), policy, missing_ok=True)
        if isinstance(robots, Unavailable):
            return Unavailable(url, 'robots.txt could not be read: ' + robots.reason)
        if not robots_allows(robots.body, url):
            return Unavailable(url, 'robots.txt disallows automated access')
        return self.fetch(url, policy)


class _Served:
    def __init__(self, data):
        self.data = data

    def read(self):
        return self.data

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def fixture_opener(directory):
    """Serve <directory>/<fixture_name(url)>.html; anything missing is a URLError."""
    def opener(request, timeout=None):
        url = request.full_url if hasattr(request, 'full_url') else request
        path = Path(directory) / (fixture_name(url) + '.html')
        if not path.is_file():
            raise urllib.error.URLError('no fixture for ' + url)
        return _Served(path.read_bytes())
    return opener


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Never follow a redirect: its target's terms and robots.txt were not checked."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def default_opener(*handlers):
    return urllib.request.build_opener(NoRedirect, *handlers).open


def opener_from_environment(environ=os.environ):
    directory = environ.get('VOCAB_WEB_FIXTURES')
    return fixture_opener(directory) if directory else default_opener()


def automation_from_environment(environ=os.environ):
    """A test seam: VOCAB_WEB_AUTOMATION names {host: {"permitted": bool, "terms": ...}}."""
    path = environ.get('VOCAB_WEB_AUTOMATION')
    if not path:
        return AUTOMATION
    value = json.loads(Path(path).read_text(encoding='utf-8'))
    return {host: (Permitted if entry.get('permitted') else Forbidden)(str(entry.get('terms', '')), 'test seam')
            for host, entry in value.items()}


def juls_dictionary_url(lemma):
    return 'https://slovnik.juls.savba.sk/?w=' + urllib.parse.quote(lemma) + '&s=exact&c=&cs=&d=kssj4'


ISO_DATE = re.compile(r'\d{4}-\d{2}-\d{2}')


def _text(value, path):
    """The non-empty, encodable string at path, or the fault naming it."""
    if not isinstance(value, str) or not value.strip():
        return None, path + ' must be a non-empty string'
    if not encodable(value):
        return None, path + ' must be valid UTF-8 text'
    return value, None


def _calendar_date(text):
    try:
        datetime.date.fromisoformat(text)
        return True
    except ValueError:
        return False


def _manual_problem(value):
    if not isinstance(value, dict):
        return '$ must be an object'
    for field in ('url', 'edition', 'terms', 'retrieved'):
        _, fault = _text(value.get(field), '$.' + field)
        if fault:
            return fault
    if not ISO_DATE.fullmatch(value['retrieved']) or not _calendar_date(value['retrieved']):
        return '$.retrieved must be an ISO date (YYYY-MM-DD)'
    senses = value.get('senses')
    if not isinstance(senses, list) or not senses:
        return '$.senses must be a non-empty list'
    for i, sense in enumerate(senses):
        at = '$.senses[%d]' % i
        if not isinstance(sense, dict):
            return at + ' must be an object'
        for field in ('number', 'gloss'):
            _, fault = _text(sense.get(field), at + '.' + field)
            if fault:
                return fault
        phrases = sense.get('phrases')
        if not isinstance(phrases, list) or not phrases:
            return at + '.phrases must be a non-empty list'
        for j, phrase in enumerate(phrases):
            _, fault = _text(phrase, '%s.phrases[%d]' % (at, j))
            if fault:
                return fault
        examples = sense.get('examples')
        if not isinstance(examples, list) or not examples:
            return at + '.examples must be a non-empty list'
        for j, example in enumerate(examples):
            ex = '%s.examples[%d]' % (at, j)
            if not isinstance(example, dict):
                return ex + ' must be an object'
            for field in ('text', 'locator'):
                _, fault = _text(example.get(field), ex + '.' + field)
                if fault:
                    return fault
    numbers = [s['number'] for s in senses]
    if len(set(numbers)) != len(numbers):
        return '$.senses numbers must be distinct'
    return None


def parse_manual_senses(lemma, value):
    """Meanings the owner copied by hand from the dictionary, with full provenance."""
    given = value.get('url') if isinstance(value, dict) else None
    url = given if isinstance(given, str) and encodable(given) else ''
    if not isinstance(lemma, str) or not lemma.strip():
        return Unavailable(url, 'lemma must be non-empty')
    if not encodable(lemma):
        return Unavailable(url, 'lemma must be valid UTF-8 text')
    fault = _manual_problem(value)
    if fault:
        return Unavailable(url, 'invalid senses file: ' + fault)
    def sense(entry):
        ident = 'manual:' + lemma + ':' + entry['number']
        return Sense(ident, entry['number'], short_gloss(entry['gloss']), tuple(entry['phrases']),
                     tuple(source_sentence(ex['text'], 'dictionary', 'manual', value['edition'], ex['locator'],
                                           value['retrieved'], value['terms'], ident) for ex in entry['examples']))
    return tuple(sense(entry) for entry in value['senses'])


def juls_senses(lemma, cache):
    """The dictionary's meanings, when its terms permit automated access.

    No parser exists: the dictionary's robots.txt disallows every query, so its
    markup was never obtained and is not guessed (case D-B).
    """
    url = juls_dictionary_url(lemma)
    page = cache.get(url)
    if isinstance(page, Unavailable):
        return page
    return Unavailable(url, 'no parser for the dictionary page: its markup was never obtained')


CORPUS_QUERY_URL = 'https://bonito.korpus.sk/run_guest.cgi/first'
MAX_COLLOCATES = 2


@dataclass(frozen=True)
class CorpusQuery:
    spelling: str
    collocate: object

    @property
    def cql(self):
        head = '[word="' + self.spelling + '"]'
        return head if self.collocate is None else head + ' []{0,3} [word="' + self.collocate + '"]'


@dataclass(frozen=True)
class TreebankSource:
    edition: str
    terms: str
    retrieved: str


def paradigm_spellings(paradigm):
    return frozenset(u.spelling for u in paradigm.units) | frozenset(o.form for o in paradigm.out_of_scope)


def nfc(text):
    """The composed (NFC) spelling: letters composed, every diacritic kept."""
    return unicodedata.normalize('NFC', text)


def same_spelling(a, b):
    """Linguistic identity of two spellings, whatever their Unicode composition."""
    return nfc(a) == nfc(b)


# A word token: a word character with any combining marks (U+0300-U+036F) after it, so that a
# decomposed spelling stays whole; Python's \w does not match combining marks.
WORD_TOKEN = r'(?:\w[\u0300-\u036f]*)+'


def collocates(sense, paradigm):
    """Tokens of the sense's phrases as written there: surface forms, never guessed lemmas.

    Each token is kept as written; its NFC spelling is what is filtered, excluded and deduplicated."""
    excluded = {nfc(s) for s in paradigm_spellings(paradigm) | {paradigm.lemma}}
    tokens = tuple((nfc(t), t) for phrase in sense.phrases for t in re.findall(WORD_TOKEN, phrase))
    eligible = tuple((key, t) for key, t in tokens if len(key) > 2 and key not in excluded)
    first = tuple(t for i, (key, t) in enumerate(eligible) if key not in {k for k, _ in eligible[:i]})
    return first[:MAX_COLLOCATES]


def search_patterns(sense, spelling, paradigm):
    """At most three queries per meaning and form: one per collocate, then the bare form."""
    return tuple(CorpusQuery(spelling, c) for c in collocates(sense, paradigm)) + (CorpusQuery(spelling, None),)


def corpus_query_url(query):
    return CORPUS_QUERY_URL + '?' + urllib.parse.urlencode({'corpname': 'prim-6.0-public-all', 'q': 'q' + query.cql})


def corpus_sentences(queries, cache):
    """Published corpus sentences for the queries, through the web cache.

    No concordance parser exists: the corpus query interface is closed to
    automated access (case B), so the first query returns its reason.
    """
    for query in queries:
        page = cache.get(corpus_query_url(query))
        if isinstance(page, Unavailable):
            return page
        return Unavailable(page.url, 'no parser for the corpus concordance')
    return ()


def conllu_blocks(text):
    """Each sentence of a CoNLL-U text as (metadata, token rows)."""
    def block(chunk):
        lines = chunk.splitlines()
        meta = dict(l[2:].split(' = ', 1) for l in lines if l.startswith('# ') and ' = ' in l)
        tokens = tuple(l.split('\t') for l in lines if l and not l.startswith('#'))
        return meta, tokens
    return tuple(block(chunk) for chunk in text.strip().split('\n\n') if chunk.strip())


def treebank_provenance(source, retrieved):
    split = source.id[len('ud-snk-'):] if source.id.startswith('ud-snk-') else source.id
    return TreebankSource('UD Slovak-SNK ' + source.version + ' ' + split,
                          source.licence + '; ' + source.provenance, retrieved)


def treebank_sentences(conllu_text, source, lemma):
    """Sentences with a token of the lemma. Their meaning is not established, so sense_id is None."""
    return tuple(source_sentence(meta['text'], 'treebank', 'automated', source.edition, meta['sent_id'],
                                 source.retrieved, source.terms, None)
                 for meta, tokens in conllu_blocks(conllu_text)
                 if 'text' in meta and 'sent_id' in meta and any(len(t) >= 3 and t[2] == lemma for t in tokens))
