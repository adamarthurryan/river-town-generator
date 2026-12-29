"""Task 4.7: small shops, shown on the river town. **This is a demonstration, not a pack.**

    python planning/reviews/phases-4-5/shops.py 1 2 3                # seeds, to 1500: shops by trade
    python planning/reviews/phases-4-5/shops.py --picture 1 1500     # a picture, to looks/

The old north-west European data has no shops. They were only in the Maghreb: the suq, a market street laid
out by the endowment of the great mosque once there were 60 houses (chance 0.08 in a turn of five years, so a
patience of some 62 years), and five trades that rent its shops. Here those are laid on the river town as
they are, with the Maghreb's `congregation` (the nearness of the great mosque) read as `near.faith`, the
nearness on foot to a church. The endowment is a body of its own, which lays out the row and lets the shops.

For each seed: when the row was laid out, how many shops, the houses taken for it, and the shops of each trade,
with their median walk to the nearest church and their median traffic.
"""

import sys
import time
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).parents[3]))

from packs.contexts import medieval_europe  # noqa: E402
from packs.cultures import northwest_europe  # noqa: E402
from packs.scenarios.rivertown import scenario as rivertown  # noqa: E402
from townkit.author import (  # noqa: E402
    TRADE,
    Aim,
    Body,
    Culture,
    LetShops,
    ShopStreet,
    ShopTrade,
    Site,
    Scenario,
    at_least,
    empty_shops,
    households,
)
from townkit.author.growing import grow  # noqa: E402
from townkit.common.kinds import Building, Market  # noqa: E402
from townkit.model.causes import none_stands  # noqa: E402

# The five trades of `scenarios/cultures/maghreb.toml`, with their shares and needs.
TRADES = (
    ShopTrade(
        name="bookseller",
        use="bookseller's shop",
        because="Scholars and readers come to the church",
        share=0.1,
        needs={"near.faith": 4.0},
    ),
    ShopTrade(
        name="perfumer",
        use="perfumer's shop",
        because="Scent and spices sell best where people gather to pray",
        share=0.18,
        needs={"near.faith": 3.4, "traffic": 0.1},
    ),
    ShopTrade(
        name="cloth_seller",
        use="cloth shop",
        because="Good cloth needs passing trade and safe keeping near the centre",
        share=0.27,
        needs={"near.faith": 2.2, "traffic": 0.4},
    ),
    ShopTrade(
        name="shoemaker",
        use="shoemaker's shop",
        because="Shoes sell to everyone who passes",
        share=0.25,
        needs={"traffic": 0.6},
    ),
    ShopTrade(
        name="coppersmith",
        use="coppersmith's shop",
        because="The hammering is kept away from the church",
        share=0.2,
        needs={"near.faith": -1.5, "traffic": 0.3},
    ),
)

ROW = ShopStreet(
    because="Rents from shops pay for the church",
    title="Shambles",
    form=northwest_europe.STRIPS,
    reach=105.0,
    front=(2.4, 3.6),
    depth=(2.6, 3.4),
    centre_of=(TRADE,),
    cleared="Front rooms taken for shops",
    told="The shops are laid out",
    note="{shops} small shops line the main street, in the front rooms of the houses.",
    short="Shops",
)
LET = LetShops(
    because="The shop goes to the trade that bids most for it",
    trades=TRADES,
    materials=northwest_europe.MATERIALS,
)
ENDOWMENT = Body(
    name="endowment",
    title="the endowment of the church",
    aims=(
        Aim(name="shops", project=ROW, when=at_least(households, 60) & none_stands(Market), patience=62.0),
        Aim(name="letting", project=LET, when=empty_shops(LET), patience=0.5),
    ),
)


def culture(site: Site) -> Culture:
    found = northwest_europe.culture(site)
    found.add(ENDOWMENT)
    return found


SCENARIO = Scenario(
    name="River town, with the shops of the suq",
    site=rivertown.site,
    size=rivertown.size,
    context=medieval_europe.context,
    peoples=(culture,),
    first=rivertown.first,
    last=rivertown.last,
    turn=rivertown.turn,
)
LAST = 1500


def measure(seed: int) -> dict[str, object]:
    began = time.perf_counter()
    run = grow(SCENARIO, seed, LAST)
    seconds = time.perf_counter() - began
    ask = run.world.ask
    markets = ask.ever(Market)
    shops = [one for one in ask.standing(Building) if one.shop]
    ever = [one for one in ask.ever(Building) if one.shop]
    cleared = [one for one in ask.ever(Building) if one.why and one.why.key.endswith("endowment.shops.cleared")]
    by_trade: dict[str, object] = {}
    for trade in TRADES:
        some = [one for one in shops if one.shop == trade.name]
        faith = [one.cause.decided.here for one in some if one.cause.decided and one.cause.decided.name == "near.faith"]
        by_trade[trade.name] = (len(some), round(median(faith), 2) if faith else None)
    return {
        "seed": seed,
        "laid out": [market.start for market in markets],
        "stalls": sum(len(market.stalls) for market in ask.standing(Market)),
        "shops standing": len(shops),
        "shops ever": len(ever),
        "houses taken": len(cleared),
        "by trade (count, median near.faith where it decided)": by_trade,
        "seconds": round(seconds, 1),
    }


BY_TRADE = {
    "bookseller": (40, 90, 170),
    "perfumer": (150, 60, 160),
    "cloth_seller": (60, 150, 90),
    "shoemaker": (230, 150, 30),
    "coppersmith": (200, 40, 40),
}


def picture(seed: int, year: int) -> Path:
    """Close to the heart, each shop in the colour of its trade."""
    from dataclasses import replace

    from townkit.author.look import NEAR, ROUND_THE_HEART
    from townkit.author.picture import draw, save, town_scene
    from townkit.common.widen_street import street_widths

    run = grow(SCENARIO, seed, year)
    title = f"River town, seed {seed}, {year}, with the shops of the suq (a demonstration)"
    scene = town_scene(run.world, title, widths=street_widths(run.sorts))
    shops = [one for one in run.world.ask.standing(Building) if one.shop]
    marked = [(one.geom, BY_TRADE[one.shop or ""]) for one in shops]
    keyed = [(name.replace("_", " "), colour) for name, colour in BY_TRADE.items()]
    scene = replace(scene, houses=[*scene.houses, *marked], keyed=keyed)
    path = Path(__file__).parents[3] / "looks" / f"shops-{seed}-{year}.png"
    save(draw(scene, NEAR, ROUND_THE_HEART), path)
    return path


if __name__ == "__main__":
    if sys.argv[1:2] == ["--picture"]:
        print(picture(int(sys.argv[2]), int(sys.argv[3])))
    else:
        for seed in [int(one) for one in sys.argv[1:]] or [1, 2, 3]:
            print(measure(seed), flush=True)
