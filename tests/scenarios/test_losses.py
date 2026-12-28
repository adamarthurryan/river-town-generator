"""Ground that goes from under a town. A land made up here, without a sea, loses a piece of it in the year FALLS: a strip with houses and a street; the middle, with the market; a side of the wall; the hall; or
nearly everything. A coast loses its landing and its quay. The town carries on, and all rules hold."""
import copy, functools, json
from types import SimpleNamespace
import numpy as np, shapely
import pytest
from shapely.geometry import LineString, Point, box
import rules, towns
from rivertown import events, land, losses
from rivertown.export import export
from rivertown.town import Town

FALLS = 1200
WORDS = dict(maker='the river', cause='The bank gives way after a wet winter', title='Land the river took', why='Taken by the river', left='What the river left of it', way='The way round the ground that was lost',
             note='It takes {lost}{also}.', part='site')


class Slip(land.River):
    """A river valley that loses the ground `piece`, a function of the town, in the year FALLS. The town is put on `town` by `slip`, so that a test can say what to hit: a land knows nothing of it."""
    piece = town = None

    def turn(self, t): return [self.sink(self.piece(self.town), t, **WORDS)] if t == FALLS else []


def slip(piece, name='rivertown', seed=1, **how):
    """A small town on a land that slips. What stood just before is on `T.then`."""
    first = Town.nature
    def nature(T):
        T.land.town = T
        if T.t == FALLS: T.then = dict(households=T.households, heart=T.heart, wall=T.wall and dict(T.wall), stood=[e for e in T.f if e['end'] is None], lines={r['id']: r['geom'] for r in T.roads})
        first(T); T.land.town = None
    changes = how.pop('changes', {}); changes['site'] = dict(kind='slip'); land.KINDS['slip'] = Slip; Slip.piece = staticmethod(piece); Town.nature = nature
    try: return towns.small(name, seed, changes=changes, **how)
    finally: del land.KINDS['slip']; Slip.piece = None; Town.nature = first


# ---- what the land takes
def strip(T):
    """A strip across the wall on the far side from the river, with the houses and the street there."""
    q = max(T.gates, key=lambda g: T.land.to_water[T.land.cell(g['geom'].x, g['geom'].y)])['geom']; a = np.array([q.x, q.y]); u = (T.heart - a) / np.hypot(*(T.heart - a)); n = np.array([-u[1], u[0]])
    return LineString([a - n * 45 + u * 12, a + n * 45 + u * 12]).buffer(28)


def middle(T): return Point(T.heart).buffer(62)
def through(T):
    """Across the wall in two places, clear of the middle."""
    w = T.wall['geom']; return shapely.union_all([w.interpolate(x, True).buffer(24) for x in (.3, .7)])
def hall(T): return Point(T.with_role('apart')[0]['c']).buffer(40)
def nearly_all(T): return box(0, 0, T.land.W, T.land.H).buffer(-60)


CASES = dict(strip=lambda: slip(strip, events=dict(wall=1150), houses=110),
             middle=lambda: slip(middle, events=dict(market=dict(earliest=1100, chance=.5)), houses=90),
             pieces=lambda: slip(through, events=dict(wall=1150, unwall=dict(earliest=1300)), houses=110),
             little=lambda: slip(lambda T: T.wall['geom'].buffer(12).intersection(box(*Point(T.heart).buffer(400).bounds)).difference(Point(T.heart).buffer(45)), events=dict(wall=1150), houses=110),
             hall=lambda: slip(hall, events=dict(hall=dict(earliest=1050)), houses=90),
             all=lambda: slip(nearly_all, events=dict(market=1100), houses=60),
             coast=lambda: coast())


def coast():
    """A harbour whose quay and landing go. `drown` spares nothing that matters here, so the piece is asked for straight."""
    first = Town.nature
    def nature(T):
        first(T)
        if T.t == FALLS: T.then = dict(households=T.households, heart=T.heart, landing=T.landing, stood=[e for e in T.f if e['end'] is None]); T.lost_ground(T.land.sink(Point(T.landing).buffer(60), T.t, **WORDS), .5)
    Town.nature = nature
    try: return towns.small('harbour', 5, events=dict(quay=1050), houses=90)
    finally: Town.nature = first


@functools.cache
def grown(name): return CASES[name]()


def of(*names): return pytest.mark.parametrize('T', [pytest.param(n, marks=pytest.mark.xdist_group(f'losses {n}')) for n in names], indirect=True)


@pytest.fixture
def T(request): return grown(request.param)


def records(T, *kinds): return [e for e in T.f if e['kind'] in kinds]
def standing(T, *kinds): return [e for e in records(T, *kinds) if e['end'] is None]
def told(T, id): return [l for l in T.log if l['id'] == id]
def gone(T): return shapely.union_all([e['geom'] for e in records(T, 'lost')])


# ---- in every one of them
@of(*CASES)
def test_rules(T): assert not rules.problems(rules.from_town(T))


@of(*CASES)
def test_the_town_goes_on(T):
    """People live there at the end, on streets round a middle that is on dry ground. The words of the report are in the record, and the log has its note."""
    assert T.households > 40 and T.roads and not T.land.water_mask[T.land.cell(*T.heart)]; l, = told(T, 'lost'); assert (l['year'], l['title'], l['part']) == (FALLS, WORDS['title'], 'site') and l['note'].startswith('It takes ')
    lost = records(T, 'lost'); assert lost and all((e['start'], e['end'], e['why'], e['title']) == (1000, FALLS, WORDS['why'], WORDS['title']) for e in lost)
    ended = [e for e in T.f if e['end'] == FALLS and e.get('why') == WORDS['why']]; assert {'road'} <= {e['kind'] for e in ended} and all(e['kind'] != 'plot' or e['geom'].distance(gone(T)) < 40 for e in ended)


# ---- a strip, on a land without a sea
@of('strip')
def test_a_strip_goes_with_all_that_stood_on_it(T):
    """Houses, a street and a piece of the wall. The street is cut, and joined again by a way round."""
    g = gone(T).buffer(-1); there = [e for e in T.then['stood'] if e['geom'].intersects(g)]; assert {'plot', 'building', 'road', 'wall', 'gate'} <= {e['kind'] for e in there}
    assert all(e['end'] == FALLS or e.get('was') and not e['geom'].intersects(g) for e in there) and 'sea' not in T.land.offers and not records(T, 'sea')
    cut = {e['id'] for e in there if e['kind'] == 'road'}; left = [r for r in T.f if r['kind'] == 'road' and cut & set(r.get('replaces', []))]
    assert left and {r['cause'] for r in left} == {WORDS['left']} and [r for r in records(T, 'road') if r['cause'] == WORDS['way']]


@of('strip')
def test_nobody_leaves_when_the_land_does_it_by_itself(T): assert not T.slumps and T.households >= T.then['households']


@of('strip')
def test_the_land_keeps_its_maps_right(T):
    L = T.land; k = L.lost == FALLS; assert k.sum() > 100 and L.water_mask[k].all() and not L.flood[k].any() and L.base_cost[k].min() > 100 and (L.to_water[k] == 0).all() and L.gone.area == pytest.approx(gone(T).area, rel=.02)


@of('strip')
def test_saved_as_a_hole(T, tmp_path):
    """The river is written as it was at first, and what it took has its own record. The rules hold for the saved file too."""
    export(T, tmp_path / 'town.json'); rows = json.loads((tmp_path / 'town.json').read_text()); river = shapely.union_all([shapely.Polygon(np.reshape(e['g'], (-1, 2))).buffer(0) for e in rows if e['kind'] == 'river'])
    assert river.intersection(gone(T)).area < 5 and [e['end'] for e in rows if e['kind'] == 'lost'] == [FALLS] and 'heart_was' not in rows[0]; assert not rules.problems(rules.from_file(tmp_path / 'town.json'))


# ---- a wall in pieces
@of('strip', 'pieces')
def test_a_wall_in_pieces_is_one_wall(T):
    """Each piece is a record that replaces the whole. It is as old as the whole was, and nobody may build another."""
    old, = [w for w in records(T, 'wall') if w['start'] == 1150]; parts = [w for w in records(T, 'wall') if w['start'] == FALLS]; assert old['end'] == FALLS and len(parts) >= 2 and T.wall['parts'] == parts and T.wall['start'] == 1150
    assert all(w['replaces'] == [old['id']] and w['cause'] == WORDS['left'] and w['geom'].length > losses.STUB for w in parts) and sum(w['geom'].length for w in parts) == pytest.approx(T.wall['geom'].length) and T.wall['geom'].length < T.wall['built']


@of('strip')
def test_what_a_wall_with_gaps_still_does(T):
    assert T.walled and events.CONDITIONS['walled_for']['run'](T, T.t - 1150) and not events.CONDITIONS['unwalled_for']['run'](T, 0); w = next(e for e in towns.scenario.load(towns.path('rivertown'))['events'] if e['id'] == 'wall')
    with pytest.raises(events.Impossible, match='a wall stands already'): events.VERBS['enclose']['run'](T, w, w['do'][0], None)
    assert T.gates and all(g['geom'].distance(T.wall['geom']) < 2 for g in T.gates)


@of('pieces')
def test_a_wall_in_pieces_comes_down_whole(T):
    """All pieces go in one year, and those that a street meets become ring streets."""
    assert not T.walled and T.wall['end'] == 1300 and {p['end'] for p in T.wall['parts']} == {1300} and not standing(T, 'wall', 'gate', 'postern')
    ring = [r for r in records(T, 'road') if r['ring']]; assert ring and all(r['geom'].distance(T.wall['geom']) < 12 for r in ring)


@of('little')
def test_a_wall_of_which_too_little_is_left(T):
    assert not T.walled and T.wall['end'] == FALLS and not standing(T, 'wall', 'gate', 'postern') and T.nobuild is None and ', and the town wall' in told(T, 'lost')[0]['note']
    ask = events.CONDITIONS['unwalled_for']['run']; assert ask(T, T.t - FALLS) and not ask(T, T.t - FALLS + 1)


# ---- the market and the middle of the town
@of('middle', 'all')
def test_a_market_is_founded_again(T):
    """After some years, by the same event, which draws nobody a second time. The new one stands at the new middle and says what it replaced."""
    a, b = records(T, 'market'); assert a['end'] == FALLS and a['why'] == WORDS['why'] and b['start'] >= FALLS + events.AGAIN and b['replaces'] == [a['id']] and b['end'] is None and T.with_role('trade') == [b]
    assert [l['year'] for l in told(T, 'market')] == [a['start'], b['start']] and len(T.booms) == 1 and b['geom'].distance(Point(T.heart)) < 5 and ', and the market place' in told(T, 'lost')[0]['note']


@of('middle', 'all', 'coast')
def test_the_middle_moves(T, tmp_path):
    """It is told in the log and in the saved file, and people walk to the new one."""
    l, = told(T, 'heart'); assert l['year'] == FALLS and T.moved == [[FALLS, T.then['heart']]] and np.hypot(*(T.heart - T.then['heart'])) > 10 and T.far[T.land.cell(*T.heart)] == 0
    assert T.heart_road in T.roads and T.heart_road['geom'].distance(Point(T.heart)) < 1 and gone(T).contains(Point(T.then['heart']).buffer(-1)) | (gone(T).distance(Point(T.then['heart'])) < 5)
    export(T, tmp_path / 'town.json'); m = json.loads((tmp_path / 'town.json').read_text())[0]; assert m['heart_was'] == [[FALLS, [round(float(v), 1) for v in T.then['heart']]]] and m['heart'] == [round(float(v), 1) for v in T.heart]


@of('all')
def test_a_town_that_loses_every_house(T):
    left = [p for p in T.then['stood'] if p['kind'] == 'plot' and p['end'] is None]; assert T.then['households'] > 50 and not left and any(r['through'] for r in T.roads)


# ---- the hall
@of('hall')
def test_a_hall_is_not_built_again(T):
    h, = records(T, 'hall'); assert h['end'] == FALLS and not T.with_role('apart') and not [b for b in standing(T, 'building') if b['plot'] == h['id']] and ', and the hall' in told(T, 'lost')[0]['note']
    assert len(told(T, 'hall')) == 1 and not told(T, 'heart') and T.lane_ground() is None


def test_grazed_or_lost():
    """A hall keeps the rest of its ground if it loses less than a third of it and no building, however often. After that it is lost."""
    T = CASES['hall'](); h = events.put_up(T, dict(id='x', part='culture', maker='x', cause='x'), dict(verb='stronghold', title='The keep'), Point(T.heart).buffer(30), T.heart, 3, open=False); x, y = T.heart; whole = h['geom'].area
    edge = lambda d: box(x + d, y - 40, x + 40, y + 40); assert not losses.hit(T, h, edge(20), 'x') and h['end'] is None and h['geom'].area < whole and not h['geom'].intersects(edge(20.1)) and h['was'][0][1].area == whole
    assert not losses.hit(T, h, edge(31), 'x') and len(h['was']) == 1 and losses.hit(T, h, edge(5), 'x') and h['end'] == T.t and h not in T.landmarks


# ---- a coast
@of('coast')
def test_a_coast_that_loses_its_landing(T):
    q, = records(T, 'quay'); assert (q['end'], q['why'], q['lost']) == (FALLS, WORDS['why'], 'taken') and events.CONDITIONS['quay_lost_for']['run'](T, T.t - FALLS)
    assert np.hypot(*(T.landing - T.then['landing'])) > 20 and Point(T.landing).distance(T.land.water_poly) < 1 and T.road_union.distance(Point(T.landing)) < 25 and 0 < T.access['sea'] <= .6 and [r for r in T.roads if r['through'] and r.get('by', {}).get('sea')]


@of('coast')
def test_a_share_of_the_homeless_leaves(T): assert len(T.slumps) == 1 and T.slumps[0][1] == round((int(told(T, 'lost')[0]['note'].split()[2])) / 2)


# ---- the ford
def test_a_ford_grows_with_the_river():
    """The river takes its bank beside the ford. The crossing is as wide as the water, and streets still lead through it."""
    T = slip(lambda T: Point(T.land.ford + T.land.ford_n * 30).buffer(35), houses=60, years=250); L = T.land; assert L.ford_w > 45 and L.crossing.length > 90 and not rules.problems(rules.from_town(T))
    a, b = (Point(L.ford + s * L.ford_n * (L.ford_w / 2 + 3)) for s in (-1, 1)); assert not a.intersects(L.water_poly) and not b.intersects(L.water_poly) and [r for r in T.roads if r['through'] and r['geom'].intersects(L.crossing) and r['geom'].intersects(L.water_poly)]


# ---- lanes that others hang on
def test_an_unused_lane_stays_if_streets_hang_on_it():
    """Of three streets in a row, the last with houses, the middle one is needed. Without houses at the end it is not."""
    row = [dict(id=i, geom=LineString([(50 * i, 0), (50 * i + 50, 0)])) for i in range(3)]; T = SimpleNamespace(roads=row, heart=np.zeros(2))
    assert losses.needed(T, row[1], {0, 2}) and not losses.needed(T, row[1], {0}) and not losses.needed(T, row[2], {0})
