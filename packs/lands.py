"""What the land of a site in `packs/sites/` can have that the vocabulary does not name: `site.has(CHANNEL)`.

A culture may not import a site, so what a site provides of its own stands here, where a culture can ask
for it.
"""

from townkit.author import Capability

CHANNEL = Capability(
    "feature.channel",
    "water led from an outlet in open channels, by gravity, to gardens, until it is used up",
)
"""Of the oasis (`packs/sites/oasis.py`). Each channel is a flow too, so a land that has it has `FLOW` too."""
