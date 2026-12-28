"""Who may read what, that code asks for the role of a thing that stands, and that the town does not ask what water there is (both at the end). Scenario data is read by the loader (`scenario.py`, and `mechanisms.py`, which says what is on) by a people (`people.py`), and by what comes from outside (`outside.py`); all other code asks the people, the land or the town.

The test looks at the syntax tree of each module. By custom the scenario is called `sc` everywhere, and `sc` is never the name of anything else, so any use of
that name outside the functions listed here is a fault, whether it reads a table or hands it on. So is any use of the tables of peoples still to come, but to
ask whether there are any or to make a `People` of them, and any call of the loader."""
import ast, copy, pathlib
import pytest
import towns
from rivertown import land, scenario

CODE = pathlib.Path(land.__file__).parent
READERS = {'scenario', 'mechanisms', 'people', 'outside'}
CHECKS = 'the loader calls it, to check the data before any town is made'
SITE = 'the land reads its own part of the scenario while it is made, and keeps what it needs'
MAY = {'events.check': CHECKS, 'fields.check': CHECKS, 'land.check': CHECKS, 'layers.check': CHECKS, 'plots.check': CHECKS, 'roads.check': CHECKS,
       'roles.given': 'the loader calls it, by way of the mechanisms',
       'land.needs': 'only the checks call it, to refuse what a site has not got',
       'land.make': SITE, 'land.Land.__init__': SITE, 'land.River.shape': SITE, 'land.Harbour.shape': SITE,
       'town.Town.__init__': 'it hands the scenario out to those who own its parts'}


def uses(code, module):
    """Every use of the scenario in a module, as (function, line, what it says there)."""
    out = []
    def walk(node, where, above):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)): where = f'{where}.{node.name}'
        name = node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else None
        asked = isinstance(above[-1], ast.UnaryOp) and isinstance(above[-1].op, ast.Not)
        handed = any(isinstance(a, ast.Call) and isinstance(a.func, ast.Name) and a.func.id == 'People' for a in above) and not any(isinstance(a, ast.Subscript) for a in above)
        if name in ('sc', '_texts') or name == 'scenario' and isinstance(node, ast.Name) or name == 'coming' and not (asked or handed): out.append((where, node.lineno, ast.unparse(above[-1] if isinstance(above[-1], ast.expr) else node)))
        for child in ast.iter_child_nodes(node): walk(child, where, [*above, node])
    walk(ast.parse(code), module, [None]); return out


def faults(code, module):
    may = lambda where: any(where == k or where.startswith(k + '.') for k in MAY)          # a function inside one that may, may too
    return [f'{where}, line {line}: {what}' for where, line, what in uses(code, module) if not may(where)]


MODULES = sorted(p.stem for p in CODE.glob('*.py') if p.stem not in READERS)


@pytest.mark.parametrize('module', MODULES)
def test_only_the_loader_and_the_people_read_scenario_data(module): assert not faults((CODE / f'{module}.py').read_text(), module)


def test_every_exception_is_needed():
    assert not set(MAY) - {where for m in MODULES for where, _, _ in uses((CODE / f'{m}.py').read_text(), m)}


@pytest.mark.parametrize('module, code', [
    ('shore', "def quay(T, e, v, rng): return T.sc['streets']['cut']"),
    ('town', "class Town:\n    def lane(self): N = self.sc.get('lanes')"),
    ('town', "class Town:\n    def check(self, sc): return sc['checks']"),
    ('fields', "def score(sc): return sc['x']"),
    ('fields', "def score(sc): return helper(sc)"),
    ('past', "def succeed(T): return T.coming[0]['names']"),
    ('town', "class Town:\n    def adopt(self): self.people = People(self.coming[0]['names'])"),
    ('past', "def succeed(T):\n    for c in T.coming: pass"),
    ('plan', "def lay_grid(T): return scenario.load()['streets']"),
    ('events', "def happen(T): return T.people._texts['gate']"),
    ('plan', "WIDE = sc['streets']"),
], ids=['of the town', 'get', 'a method called check', 'argument', 'handed on', 'people to come', 'part of a people to come', 'loop', 'loaded again', 'words', 'outside functions'])
def test_a_planted_read_is_caught(module, code): assert faults(code, module)


@pytest.mark.parametrize('module, code', [
    ('land', "def needs(what, only, sc): return sc['site']"),
    ('plots', "def check(sc):\n    def table(name): return sc[name]\n    return table"),
    ('past', "def succeed(T):\n    if not T.coming: return"),
    ('town', "class Town:\n    def adopt(self): self.people = People(self.coming.pop(0), 1)"),
    ('shore', "def quay(T): return T.people.streets['cut']"),
], ids=['helper of the checks', 'inside a check', 'anyone to come', 'made a people', 'asking the people'])
def test_what_is_allowed_passes(module, code): assert not faults(code, module)


# ---- what stands is asked for by its role, not by its name
NAMED = {'market', 'hall'}


def by_name(code):
    """Every place where a module asks for a market or a hall: an attribute of that name, or the name as a text. Only the verb that makes such a record may say it, in `makes`."""
    tree = ast.parse(code); said = {id(k.value) for d in ast.walk(tree) if isinstance(d, ast.FunctionDef) for c in d.decorator_list if isinstance(c, ast.Call) for k in c.keywords if k.arg == 'makes'}
    return [f'line {n.lineno}: {ast.unparse(n)}' for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr in NAMED or isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value in NAMED and id(n) not in said]


@pytest.mark.parametrize('module', sorted(p.stem for p in CODE.glob('*.py') if p.stem != 'export'))          # the saved file has the kinds of records, for the viewers
def test_no_code_asks_for_a_market_or_a_hall_by_name(module): assert not by_name((CODE / f'{module}.py').read_text())


@pytest.mark.parametrize('code', ["def finish(T):\n    if T.market: T.close(T.market, 'x')", "class Town:\n    def lane(self): return self.hall",
                                  "def bites(T): return [f for f in T.landmarks if f['kind'] == 'hall']", "def bites(T): return [f for f in T.f if f['kind'] in ('plot', 'market')]"],
                         ids=['attribute', 'of the town itself', 'kind', 'one of several kinds'])
def test_a_planted_name_is_caught(code): assert by_name(code)


def test_a_verb_may_name_what_it_makes(): assert not by_name("@verb(makes='market', title='text')\ndef open_square(T): return T.with_role('trade')")


# ---- the town and the general verbs do not ask what kind of water there is; shore.py and the land answer for that
WATER = {'sea', 'river', 'sea_gate', 'landing', 'landings', 'quays', 'port', 'tides', 'shoreline'}


def by_water(code):
    """Every place where a module asks about a sea or a river: an attribute of such a name, or the name as a text. What a verb or a condition says it needs (its decorator) does not count,
    nor does a verb that reads its own parameter: `'sea_gate' in v`, `v['sea_gate']`."""
    tree = ast.parse(code); mine = lambda n: isinstance(n, ast.Name) and n.id == 'v'
    said = {id(k) for d in ast.walk(tree) if isinstance(d, ast.FunctionDef) for c in d.decorator_list for k in ast.walk(c)}
    said |= {id(n.slice) for n in ast.walk(tree) if isinstance(n, ast.Subscript) and mine(n.value)} | {id(n.left) for n in ast.walk(tree) if isinstance(n, ast.Compare) and mine(n.comparators[0])}
    return [f'line {n.lineno}: {ast.unparse(n)}' for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr in WATER or isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value in WATER and id(n) not in said]


@pytest.mark.parametrize('module', ['town', 'events', 'losses'])
def test_the_town_does_not_ask_what_water_there_is(module): assert not by_water((CODE / f'{module}.py').read_text())


@pytest.mark.parametrize('code', ["class Town:\n    def run(self):\n        if 'sea' in self.land.offers: pass", "def enclose(T): return T.landing", "class Town:\n    def open_gates(self): return self.sea_gate",
                                  "class Town:\n    def passing(self, r): return r.get('sea', 0)", "class Town:\n    def traffic(self): return self.access['sea']"], ids=['offers', 'landing', 'gate', 'traffic by sea', 'access by sea'])
def test_a_planted_question_about_water_is_caught(code): assert by_water(code)


def test_a_verb_may_say_what_it_needs(): assert not by_water("@verb(only_with={'sea_gate': 'sea'}, sea_gate='text')\ndef enclose(T, v):\n    if 'sea_gate' in v: T.name_gate(v['sea_gate'])")


@pytest.mark.parametrize('name', ['rivertown', 'harbour'])
def test_the_land_keeps_no_table(name):
    """Once made, it has the values it needs, and no table of the scenario to look things up in later."""
    sc = copy.deepcopy(scenario.load(towns.path(name))); sc['map'].update(width=700, height=700); L = land.make(sc, 1)
    assert not [k for k, table in sc.items() if any(v is table for v in vars(L).values())]
