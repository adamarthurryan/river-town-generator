"""docs/scenario-format.md, the guide to the format: it names all that the loader knows and nothing else, and its example grows. The lists come from what the loader itself uses.
For the few tables the loader does not check, they come from what the scenario files hold."""
import glob, os, re, tomllib
import pytest
import rules, towns
from rivertown import events, fields, land, layers, mechanisms, plots, roads, roles, scenario

GUIDE = os.path.join(towns.ROOT, 'docs', 'scenario-format.md'); TEXT = open(GUIDE, encoding='utf-8').read()
BLOCKS = re.findall(r'^```toml\n(.*?)^```', TEXT, re.S | re.M)
FILES = [tomllib.load(open(f, 'rb')) for f in sorted(glob.glob(os.path.join(towns.ROOT, 'scenarios', '**', '*.toml'), recursive=True))]


def spans(s): return re.findall(r'`([^`]+)`', s)


def sections():
    """Heading -> the text up to the next heading, and heading -> the rows of its tables, each a dict by the head of the column."""
    text, tables, head, cols = {}, {}, None, None; assert '```' not in re.sub(r'(?ms)^```toml\n.*?^```', '', TEXT)
    for line in re.sub(r'(?ms)^```toml\n.*?^```', '', TEXT).split('\n'):
        if m := re.match(r'#+ (.*)', line): head, cols = m[1], None; assert head not in text, f'two headings "{head}"'; text[head] = ''; continue
        if head: text[head] += line + '\n'
        if not line.startswith('|'): cols = None; continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        if cols is None: cols = cells; assert head not in tables, f'two tables under "{head}"'; tables[head] = []; continue
        assert len(cells) == len(cols), line
        if set(cells[0]) != {'-'}: tables[head].append(dict(zip(cols, cells)))
    return text, tables


SECTION, TABLE = sections()


def names(head, column=None):
    """What the first column of a table names, or another. Each name once."""
    out = [x for r in TABLE[head] for x in (spans(r[column]) if column else spans(next(iter(r.values()))))]; assert len(out) == len(set(out)), f'"{head}" names something twice'; return set(out)


def needed(head): return {spans(next(iter(r.values())))[0] for r in TABLE[head] if r['Needed'].startswith('yes')}


# ---- the tables of keys, each with (what must be there, what may be); `more` is not always needed, or not always allowed
def used(*path):
    """The keys that the scenario files hold at a place: `*` is any key, and a list is looked through."""
    now = FILES
    for k in path: now = [y for x in now if isinstance(x, dict) for y in (x.values() if k == '*' else [x[k]] if k in x else [])]; now = [y for x in now for y in (x if isinstance(x, list) else [x])]
    return {k for x in now if isinstance(x, dict) for k in x}


def compounds(key): return {k for d in FILES for t in [d, *d.get('on', {}).values()] for a in t.get('agents', {}).values() if a.get('project') == 'compound' for x in [a.get(key, {})] for y in (x if isinstance(x, list) else [x]) for k in y}


def agent(project): must, may = scenario.AGENTS[project]; return must, may


COURT = plots.FORMS['courtyards'].keys; SEA, ANY = land.KINDS['harbour'].keys, land.KINDS['river'].keys
CHECKED = {
    '`[[then]]`': (set(), scenario.THEN),
    '`[site]`': (ANY, SEA - ANY),
    '`[traffic]`': (land.TRAFFIC[None], land.TRAFFIC['river']),
    '`[context]`': (scenario.TITLED, set()),
    '`[tradition]`': (scenario.TITLED, set()),
    '`[culture]`': (set(), scenario.CULTURE),
    '`[time]`': (scenario.TIME, set()),
    '`[[routes]]`': (roads.ROUTE, set()),
    '`[plots]`': (plots.KEYS, {'split_over', 'yard_material'} | COURT),
    '`[streets]`': (plots.STREETS, set()),
    '`[lanes]`': (plots.LANES, {'closed', 'old'}),
    '`[lanes.closed]`': (plots.CLOSED, set()),
    '`[agents.household]`': agent('household'),
    'A trade: `project = "plot"`': agent('plot'),
    'A public building: `project = "compound"`': agent('compound'),
    'A shop: `project = "shop"`': agent('shop'),
    '`buys` of a trade': (scenario.BUYS, set()),
    '`shops` of a public building': (scenario.SHOPS, set()),
    '`emits`: what an agent gives off': (scenario.EMITS, set()),
    '`[land_value]`': (fields.VALUE, set()),
    '`[[maps]]`': (fields.MAP, set()),
    '`[[layers]]`': (layers.NEEDED, layers.KEYS - layers.NEEDED),
    '`[materials.<name>]`': ({'life'}, scenario.MATERIAL - {'life'}),
    '`[country]`': (set(scenario.COUNTRY) | scenario.TITLES, set()),
    '`[names]`': (set(scenario.NAMES), {'sea'}),
    'An event': (events.NEEDED, events.KEYS - events.NEEDED)}
UNCHECKED = {                             # the loader passes these over, so the guide is held against what the files use
    'The top of a scenario': {k for d in FILES if 'parts' in d for k in d} - set().union(*scenario.HOLDS.values()) - {'parts', 'map', 'then'} | {'closing'},
    '`[parts]`': set(scenario.PARTS),
    '`[map]`': used('map'),
    '`[growth]`': used('growth'),
    '`[rock]`': used('rock'),
    '`[[rock.layers]]`': used('rock', 'layers'),
    '`when` of a public building': compounds('when'),
    '`yard` of a public building': compounds('yard'),
    '`buys` of a public building': compounds('buys'),
    '`buildings`': compounds('buildings')}
SPECIAL = {'What each file may hold', 'Forms: what a people does on some lands only', 'What each mechanism asks for', 'Words', 'Settings', '5. Fields: what an agent can read about a place', 'When it may happen',
           'Conditions that ask about the town', 'Kinds of parameter', '7. Roles', '8. Forms of plot', '9. Checks that will stop you'}


@pytest.mark.parametrize('head', CHECKED)
def test_keys(head):
    must, may = CHECKED[head]; assert names(head) == must | may
    assert needed(head) - may == must and not {k for k in needed(head) & may if 'only' not in next(r['Needed'] for r in TABLE[head] if k in spans(r['Key']))}


@pytest.mark.parametrize('head', UNCHECKED)
def test_keys_that_only_the_files_know(head): assert names(head) == UNCHECKED[head]


def test_every_table_is_checked(): assert set(TABLE) == SPECIAL | set(CHECKED) | set(UNCHECKED) | {f'`{v}`' for v in events.VERBS}


# ---- the tables of other things
def test_what_each_file_may_hold():
    rows = {re.sub(r'\W', '', next(iter(r.values()))): r for r in TABLE['What each file may hold']}; assert set(rows) == set(scenario.HOLDS) | {'scenario'}
    for part, keys in scenario.HOLDS.items(): assert set(spans(rows[part]['May hold'])) == keys, part
    top = set(spans(rows['scenario']['May hold'])); assert scenario.NOT_ON_TOP <= top and top - scenario.NOT_ON_TOP == {'parts', 'map', 'name', 'people', 'then'}


def test_every_table_a_file_may_hold_is_explained():
    """Under a heading of its own, or of its entries."""
    heads = ' '.join(TABLE) + ' '.join(SECTION); heads += ' [uses' if '`uses`' in SECTION['`[culture]`'] else ''
    for k in set().union(*scenario.HOLDS.values()) - {'closing', 'agents', 'materials', 'texts', 'events', 'on'}: assert f'[{k}' in heads, k


def test_lands(): assert names('Forms: what a people does on some lands only') == land.LANDS


def test_mechanisms():
    rows = {re.sub('`', '', r['Mechanism']): r for r in TABLE['What each mechanism asks for']}; known = {m['name'].replace('"', ''): m for m in mechanisms.everything() if m['words'] | m['stands'] or m['settings']}; assert set(rows) == set(known)
    for k, m in known.items():
        words = re.findall(r'`(\w+)`( \*)?', rows[k]['Words']); assert {w for w, star in words if not star} == m['words'] and {w for w, star in words if star} == m['stands'], k
        assert set(spans(rows[k]['Settings'])) == set(m['settings']), k


def test_words():
    assert names('Words') == set().union(*(m['words'] | m['stands'] for m in mechanisms.everything()))
    assert {spans(r['Word'])[0]: f for r in TABLE['Words'] for f in re.findall(r'\{(\w+)\}', r['What it is written on'])[:1]} == mechanisms.QUOTES


def test_settings():
    fixed = {k: v for m in mechanisms.everything() for k, v in m['settings'].items()}; one = dict(materials=['<name>'], routes=[dict(id='<id>')])
    assert {spans(r['Setting'])[0]: float(r['Left out']) for r in TABLE['Settings']} == fixed | mechanisms.pulls(one) | mechanisms.routes(one)


def test_fields():
    rows = TABLE['5. Fields: what an agent can read about a place']; assert {spans(r['Field'])[0] for r in rows} == set(fields.FIELDS)
    assert {spans(r['Field'])[0]: m[1].lower() for r in rows if (m := re.search(r'\*\*(\w+) only', r['Meaning']))} == fields.ONLY


def test_conditions():
    assert names('When it may happen') == events.WHEN; rows = TABLE['Conditions that ask about the town']
    assert {spans(r['Condition'])[0]: r['Needs'] or None for r in rows} == {k: c['only'] for k, c in events.CONDITIONS.items()}


def test_verbs_all_there(): assert {h.strip('`') for h in SECTION if re.fullmatch(r'`\w+`', h)} - {'buildings'} == set(events.VERBS)


@pytest.mark.parametrize('verb', events.VERBS)
def test_verb(verb):
    V, head = events.VERBS[verb], f'`{verb}`'; text = SECTION[head]; rows = {spans(r['Parameter'])[0]: r for r in TABLE[head]}
    assert {k: spans(r['Kind'])[0] for k, r in rows.items()} == V['params']
    assert {k for k, r in rows.items() if r['Needed'] != 'yes'} == V['optional'] - ({'roles'} if V['must'] else set()) and all(r['Needed'] == 'yes' or r['Needed'].startswith('no: ') for r in rows.values())
    facts = re.search(r'^Facts: (.*)$', text, re.M); assert set(re.findall(r'`(\w+)` \(', facts[1]) if facts else ()) == V['facts']
    above = text.split('|')[0]; assert (f'Needs a {V["only"]}.' in above) == bool(V['only']); assert {k for k, r in rows.items() if 'Needs a sea' in r['Meaning']} == {k for k, only in V['only_with'].items() if only == 'sea'}
    assert set(spans(above)) >= set(V['can']) | set(V['must'])


def test_kinds_of_parameter(): assert names('Kinds of parameter') == set(events.SAY) >= {k for V in events.VERBS.values() for k in V['params'].values()}
def test_roles(): assert names('7. Roles') == set(roles.ROLES)


def test_forms_of_plot():
    rows = {spans(r['Form'])[0]: r for r in TABLE['8. Forms of plot']}; assert set(rows) == set(plots.FORMS)
    for k, F in plots.FORMS.items(): assert F.keys <= set(spans(rows[k]['What goes with it'])), k


def test_messages():
    """Each piece of a message that the guide quotes stands somewhere in the code."""
    code = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(os.path.join(towns.ROOT, 'rivertown', '*.py')))
    for r in TABLE['9. Checks that will stop you']:
        for piece in r['Message'][1:-1].split('…'):
            piece = piece.strip(' ,;"'); assert piece in code, piece


def test_links():
    """Every link within the guide goes to a heading."""
    slug = lambda h: re.sub(r'[^\w\- ]', '', h.lower()).replace(' ', '-'); assert set(re.findall(r'\]\(#([^)]+)\)', TEXT)) <= {slug(h) for h in SECTION}


# ---- the example
def test_example(tmp_path):
    """The two files of section 2, as they stand in the guide."""
    assert len(BLOCKS) == 2
    for b in BLOCKS:
        f = tmp_path / b.split('\n')[0][2:]; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(b, encoding='utf-8')
    for k in ('sites', 'contexts'): os.symlink(os.path.join(towns.ROOT, 'scenarios', k), tmp_path / 'scenarios' / k)
    name = str(tmp_path / 'scenarios' / 'moorland'); T = towns.small(name, 1, events=dict(fair=1100))
    assert T.households > 40 and not rules.problems(rules.from_town(T))
    assert any(p['trade'] == 'potter' for p in T.plots.values()) and T.with_role('trade') and T.log[0]['title'] == 'A few houses at the ford'
