"""Small pixel-art sprites, authored the same way as the fonts.

Each sprite is rows of characters mapping to colours: '.' is transparent and
every other character is a palette entry. Editing a sprite means editing the
picture, which is the point -- at this size, drawing in a paint program and
importing is more trouble than typing it.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .palette import RGB, parse


@dataclass(frozen=True)
class Sprite:
    rows: tuple[str, ...]
    palette: dict[str, str] = field(default_factory=dict)

    @property
    def width(self) -> int:
        return max((len(r) for r in self.rows), default=0)

    @property
    def height(self) -> int:
        return len(self.rows)

    def color_for(self, ch: str, override: dict[str, str] | None = None) -> RGB | None:
        if ch == ".":
            return None
        table = {**self.palette, **(override or {})}
        value = table.get(ch)
        return parse(value) if value else None


# Grey marl sweatpants: elastic waistband, drawstring, baggy through the
# thigh, elastic cuffs.
SWEATPANTS = Sprite(
    rows=(
        "------------------------",   # elastic waistband
        "------------------------",
        "------------------------",
        "##########+##+##########",   # drawstring
        "##########+##+##########",
        "##########+##+##########",
        "########################",
        "###########..###########",   # crotch
        "##########....##########",
        "##########....##########",
        ".#########....#########.",   # and from here the taper, which is the
        ".#########....#########.",   # whole silhouette: baggy at the hip,
        "..########....########..",   # narrow at the ankle. Without it this
        "..########....########..",   # reads as shorts.
        "..########....########..",
        "...#######....#######...",
        "...#######....#######...",
        "...#######....#######...",
        "....######....######....",
        "....######....######....",
        "....######....######....",
        "....######....######....",
        "....------....------....",   # gathered cuffs
        "....------....------....",
        "....------....------....",
    ),
    palette={
        "#": "#8c8c91",     # the marl itself
        "-": "#5a5a5f",     # waistband and cuffs, a shade darker
        "+": "#d7d7dc",     # drawstring
    },
)


# An orb web. Built from eight spokes and two rings rather than drawn freehand,
# because a web is geometry and hand-placed pixels wobble.
#
# Two things make it read at this size. The hub is left OPEN: with the spokes
# carried all the way in they merge into a solid bar across the middle and the
# whole thing reads as a wheel. And there are only two rings -- three filled the
# gaps between them and it turned to mush at 1:1.
SPIDERWEB = Sprite(
    rows=(
        "............##...........",
        "..........###.##.........",
        "........##..#...##.......",
        "......##....#.....##.....",
        "....##......#.......#....",
        "...#.#.....###.....##....",
        "...#..#..##.#.##..#..#...",
        "..#....##...#...##...#...",
        "..#....##...#...##....#..",
        ".#....#..#.....#..#...#..",
        ".#....#...........#....#.",
        "#....#.............#...#.",
        "#########.......#########",
        ".#...#.............#....#",
        ".#....#...........#....#.",
        "..#...#..#.....#..#....#.",
        "..#....##...#...##....#..",
        "...#...##...#...##....#..",
        "...#..#..##.#.##..#..#...",
        "....##.....###.....#.#...",
        "....#.......#......##....",
        ".....##.....#....##......",
        ".......##...#..##........",
        ".........##.###..........",
        "...........##............",
    ),
    palette={"#": "#dcdce4"},      # old silk, not quite white
)


# Leaves. The palette is per-sprite, but `color_for` takes an override, which
# is how the countdown scatters the same leaf in half a dozen autumn shades
# without needing half a dozen sprites.
MAPLE_LEAF = Sprite(
    rows=(
        "....#....",
        ".#..#..#.",
        ".##.#.##.",
        "..#####..",
        ".#######.",
        "..#####..",
        "...###...",
        "....#....",
        "....#....",
    ),
    palette={"#": "#e07414"},
)

OAK_LEAF = Sprite(
    rows=(
        "...##....",
        "..####...",
        ".#####...",
        "..####...",
        ".#####...",
        "..####...",
        "...###...",
        "....#....",
        "....#....",
    ),
    palette={"#": "#b4541a"},
)

# Too small to be any particular tree. For leaves far enough away that the
# shape has stopped mattering.
LEAF_SPECK = Sprite(
    rows=(
        ".###.",
        "#####",
        "#####",
        ".###.",
        "..#..",
    ),
    palette={"#": "#c8641c"},
)


# A pumpkin, not a jack-o'-lantern -- it earns its place on a harvest panel as
# well as a Halloween one.
#
# The ridges are what make it read. Without the darker columns this is an
# orange ball with a stem, and there is no other cue at this size: no specular
# highlight survives, no outline fits. Five lobes, graduated 3-4-7-4-3 so the
# middle one faces you and the outer pair fall away, and the body stays wider
# than it is tall -- that is the rest of the silhouette.
#
# Body is an ellipse 25 across by 16 high, with the ridges laid on at 0.35 and
# 0.78 of each row's half-width so they converge toward the poles the way they
# do on a real one. Computed rather than placed by hand, for the same reason
# the web is: curves wobble when you type them.
PUMPKIN = Sprite(
    rows=(
        "..............ss.........",
        ".............sss.........",
        "............sss..........",
        "...........ssss..........",
        "........#########........",
        ".....##=##=###=##=##.....",
        "...##=###=#####=###=##...",
        "..##=###=#######=###=##..",
        ".##=####=#######=####=##.",
        "###=####=#######=####=###",
        "###=####=#######=####=###",
        "###=####=#######=####=###",
        "###=####=#######=####=###",
        "###=####=#######=####=###",
        "###=####=#######=####=###",
        ".##=####=#######=####=##.",
        "..##=###=#######=###=##..",
        "...##=###=#####=###=##...",
        ".....##=##=###=##=##.....",
        "........#########........",
    ),
    palette={
        "#": "#ef7d1a",     # flesh
        "=": "#b4500f",     # the ridges between the lobes
        "s": "#5d7c34",     # stem
    },
)


# Candy corn: white tip, orange middle, yellow base, in that order from the
# point. Getting the order backwards is the usual mistake and it stops looking
# like candy corn immediately.
#
# The base is rounded off over the last two rows. Left square it reads as a
# traffic cone -- the same three-banded shape without the softness.
CANDY_CORN = Sprite(
    rows=(
        ".......w.......",
        "......www......",
        "......www......",
        ".....wwwww.....",
        ".....wwwww.....",
        "....wwwwwww....",
        "....wwwwwww....",
        "....ooooooo....",
        "...ooooooooo...",
        "...ooooooooo...",
        "...ooooooooo...",
        "..ooooooooooo..",
        "..ooooooooooo..",
        "..ooooooooooo..",
        ".ooooooooooooo.",
        ".ooooooooooooo.",
        ".yyyyyyyyyyyyy.",
        ".yyyyyyyyyyyyy.",
        "yyyyyyyyyyyyyyy",
        "yyyyyyyyyyyyyyy",
        "yyyyyyyyyyyyyyy",
        "yyyyyyyyyyyyyyy",
        "yyyyyyyyyyyyyyy",
        ".yyyyyyyyyyyyy.",
        "...yyyyyyyyy...",
    ),
    palette={
        "w": "#f4f1e6",     # cream rather than white; pure white glares here
        "o": "#f28c1c",
        "y": "#f6cf3e",
    },
)


# A turkey, front on, the way children draw them -- which is the only view
# that reads at this size. In profile it is a brown bird; it is the fan that
# says turkey.
#
# The fan is three bands, red outside to yellow in, broken into seven feathers
# by dark quills. Without the quills it is a sunset behind a potato. Head and
# body are one round shape, with the wattle hanging over the breast: a
# separate head on a neck is too small here to carry a face.
TURKEY = Sprite(
    rows=(
        "......rr...rrr...rr......",
        "....rrrrr.rrrrr.rrrrr....",
        "..r.rrrrr-rrrrr-rrrrr.r..",
        ".rr-rooor-rrrrr-rooor-rr.",
        ".rr-ooooo-ooooo-ooooo-rr.",
        "rro-ooooo-ooooo-ooooo-orr",
        "rro-oyyyo-oyyyo-oyyyo-orr",
        "rro-oyyyy-yyyyy-yyyyo-orr",
        "rro-yyyyy-bbbbb-yyyyy-orr",
        "rroo-yyybbbbbbbbbyyy-oorr",
        "rroyy-bbbkbbbbbkbbb-yyorr",
        "rroyy-bbbbbYYYbbbbb-yyorr",
        "rroyy-bbbbbbRbbbbbb-yyorr",
        "rroyy-bbbbbbRbbbbbb-yyorr",
        ".roy-bbbbbbbRbbbbbbb-yor.",
        "......bbbBBBBBBBbbb......",
        ".....bbbBBBBBBBBBbbb.....",
        ".....bbBBBBBBBBBBBbb.....",
        ".....bbBBBBBBBBBBBbb.....",
        "......bbBBBBBBBBBbb......",
        ".......bbBBBBBBBbb.......",
        "........bbbbbbbbb........",
        ".........Y.....Y.........",
        "........YYY...YYY........",
    ),
    palette={
        "r": "#c0392b",     # outer band of the fan
        "o": "#e67e22",
        "y": "#f1c40f",
        "-": "#6b3a1f",     # quills between the feathers
        "b": "#7a4a24",     # body
        "B": "#9c6232",     # breast, lighter so the body has a front
        "k": "#000000",     # eyes
        "Y": "#f0b030",     # beak and feet
        "R": "#d6202a",     # wattle
    },
)


# A slice of pumpkin pie, point to the left, seen from a little above so the
# top shows as well as the cut face. Both are needed: the top alone is an
# orange triangle, the face alone is a layered bar.
#
# The crust is what makes it pie rather than cheese -- pale, raised at the back
# where the rim is, and running under the whole slice. The whipped cream sits
# toward the point, where it would be put.
PUMPKIN_PIE = Sprite(
    rows=(
        "....................cc..",
        "...................cccC.",
        ".............w.....cccC.",
        "............www...#cccC.",
        "...........wwwww###cccC.",
        "..........wwwwwww##cccC.",
        ".........wwwwwwwww#cccC.",
        ".......####wwwww###cccC.",
        ".....##############cccC.",
        "..#################cccC.",
        "fffffffffffffffffffcccCC",
        ".ffffffffffffffffffcccCC",
        "..cccccccccccccccccccccC",
        "...ccccccccccccccccccCC.",
    ),
    palette={
        "#": "#c9631c",     # filling, top
        "f": "#a84d14",     # filling, cut face -- darker, it faces away from the light
        "c": "#e0b066",     # crust
        "C": "#b8833e",     # crust in shadow
        "w": "#f6f1e4",     # whipped cream
    },
)


# An acorn, sized to be scattered like the leaves. The cap has to be darker
# and wider than the nut, or it reads as a mushroom upside down.
ACORN = Sprite(
    rows=(
        "...s...",
        ".ccccc.",
        "ccCcCcc",
        ".ccccc.",
        ".nnnnn.",
        ".nnnnN.",
        ".nnnnN.",
        "..nnN..",
        "...n...",
    ),
    palette={
        "s": "#4a3018",     # stalk
        "c": "#7a5530",     # cap
        "C": "#5a3c20",     # cap, the scales
        "n": "#c08a3e",     # nut
        "N": "#9a6a2a",     # nut in shadow
    },
)


# The Golden Snitch. The wings are what make it the Snitch rather than a gold
# coin, so they are broad -- thin wings read as a necklace with a pendant. They
# sweep up and out from the sides, with the feathers broken along the trailing
# edge. The ball is lit from the top left and shaded bottom right, which is
# just enough to make it a sphere.
SNITCH = Sprite(
    rows=(
        "ww.......................ww",
        "wwww...................wwww",
        ".wwwwww....ggggg....wwwwww.",
        ".wwwwwwww.gHHgggg.wwwwwwww.",
        "..wWwWwWwgHHggggggwWwWwWw..",
        "...w.w.wwgHgggggggww.w.w...",
        ".........gggggggdg.........",
        ".........ggggggddg.........",
        "..........gggdddd..........",
        "...........ddddd...........",
    ),
    palette={
        "w": "#ece8da",     # wings
        "W": "#b9b4a2",     # the gaps between the feathers
        "g": "#e3b230",     # gold
        "H": "#fff0a0",     # highlight
        "d": "#a87c1c",     # gold in shadow
    },
)


# One of the floating candles from the Great Hall. Small on purpose: these are
# for setting in rows above a line of text, not for standing alone. No holder
# and no base -- floating is the joke.
FLOATING_CANDLE = Sprite(
    rows=(
        "..y..",
        ".yoy.",
        ".yoy.",
        "..y..",
        "..k..",
        "wwwwW",
        "wwwwW",
        "wwwwW",
        "wwwwW",
        "wwwwW",
        "wwwwW",
        "wwwwW",
        "wwwwW",
    ),
    palette={
        "y": "#ffd75a",     # flame
        "o": "#ff8c1e",     # its hot centre
        "k": "#3a3a3a",     # wick
        "w": "#efe6cf",     # wax
        "W": "#cbbf9f",     # wax in shadow, so it is a cylinder, not a slab
    },
)


# The four house banners, as they hang in the Great Hall: cloth on a rod,
# trimmed in the house's second colour, cut to a swallowtail at the foot, the
# animal in the middle. 28 tall so a row of them fits the panel with a pixel
# to spare above and below.
#
# The animals have eleven pixels across, so each is built on the one feature
# that says what it is: the lion's mane around a lighter face, the snake's
# S with a head and a red tongue, the eagle's spread wings, the badger's
# black stripes through the eyes on a white face. The colours do the rest --
# scarlet and gold, green and silver, blue and bronze, yellow and black are
# recognisable before the animal is.
#
# Hufflepuff's black trim is a dark brown instead: true black disappears
# against an unlit panel, and the banner would lose its edge.
GRYFFINDOR_BANNER = Sprite(
    rows=(
        "===============",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tff#f#f#f#fft.",
        ".tf#########ft.",
        ".t###LLLLL###t.",
        ".t##LkLLLkL##t.",
        ".t##LLLLLLL##t.",
        ".t##LLkkkLL##t.",
        ".t###LLkLL###t.",
        ".tf##LkLkL##ft.",
        ".tff#######fft.",
        ".tffff###fffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tfffff.ffffft.",
        "..tffff.fffft..",
        "...tfff.ffft...",
        "....tff.fft....",
        ".....tf.ft.....",
        "......t.t......",
    ),
    palette={
        "=": "#8a6a2a",     # the rod it hangs from
        "f": "#7f0909",     # the cloth
        "t": "#d3a625",     # trim
        "#": "#d3a625",     # the emblem
        "k": "#3a0404",     # detail
        "L": "#f0cf6a",     # the face, lighter than the mane
    },
)


SLYTHERIN_BANNER = Sprite(
    rows=(
        "===============",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffff####ffft.",
        ".tfff##ff###ft.",
        ".tfff##ff#k##t.",
        ".tfff##fff###t.",
        ".tffff####ffrt.",
        ".tffffff###fft.",
        ".tfffffff##fft.",
        ".tf##ffff##fft.",
        ".tff######ffft.",
        ".tfff###ffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tfffff.ffffft.",
        "..tffff.fffft..",
        "...tfff.ffft...",
        "....tff.fft....",
        ".....tf.ft.....",
        "......t.t......",
    ),
    palette={
        "=": "#6b6b6b",     # the rod it hangs from
        "f": "#1a472a",     # the cloth
        "t": "#aaaaaa",     # trim
        "#": "#c8c8c8",     # the emblem
        "k": "#c0392b",     # detail
        "r": "#c0392b",     # tongue
    },
)


RAVENCLAW_BANNER = Sprite(
    rows=(
        "===============",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tfffff#ffffft.",
        ".tffff###fffft.",
        ".t#fff#k#fff#t.",
        ".t##ff###ff##t.",
        ".t###f###f###t.",
        ".t###########t.",
        ".tf#########ft.",
        ".tfff#####ffft.",
        ".tffff###fffft.",
        ".tfff#f#f#ffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tfffff.ffffft.",
        "..tffff.fffft..",
        "...tfff.ffft...",
        "....tff.fft....",
        ".....tf.ft.....",
        "......t.t......",
    ),
    palette={
        "=": "#6b4a2a",     # the rod it hangs from
        "f": "#0e1a40",     # the cloth
        "t": "#946b2d",     # trim
        "#": "#b98a45",     # the emblem
        "k": "#0e1a40",     # detail
    },
)


HUFFLEPUFF_BANNER = Sprite(
    rows=(
        "===============",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".t#fffffffff#t.",
        ".t###fWWWf###t.",
        ".t####WWW####t.",
        ".t##e#WWW#e##t.",
        ".tW###WWW###Wt.",
        ".tWW##WWW##WWt.",
        ".tfWW#WWW#WWft.",
        ".tffWWWWWWWfft.",
        ".tfffWWkWWffft.",
        ".tffffWWWfffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tffffffffffft.",
        ".tfffff.ffffft.",
        "..tffff.fffft..",
        "...tfff.ffft...",
        "....tff.fft....",
        ".....tf.ft.....",
        "......t.t......",
    ),
    palette={
        "=": "#5a4a2a",     # the rod it hangs from
        "f": "#ecb939",     # the cloth
        "t": "#6b4a1c",     # trim
        "#": "#1c1a18",     # the emblem
        "W": "#f4f1e6",     # white of the face
        "e": "#f4f1e6",     # eyes
        "k": "#1c1a18",     # detail
    },
)


# --- Christmas ---------------------------------------------------------------
#
# Mostly small on purpose: these are what the Christmas layer (layers.py) tucks
# into the blank beside a panel's content, so they have to fit the gaps that
# real panels leave -- often a dozen pixels or less. Santa and the big tree are
# the exceptions, for the countdown, where they are the subject.

# A tree in three tiers with a star on top. The tiers stepping in is what makes
# it a fir rather than a green triangle; the trunk is what makes it a tree
# rather than an arrow.
XMAS_TREE = Sprite(
    rows=(
        "....y....",
        "...yyy...",
        "....g....",
        "...ggg...",
        "..ggrgg..",
        "...ggg...",
        "..gggbg..",
        ".ggggggg.",
        "..ggggg..",
        ".gyggggg.",
        "ggggggrgg",
        "....t....",
        "....t....",
    ),
    palette={
        "y": "#ffd23c",     # star, and a bauble
        "g": "#1e9a46",
        "r": "#ff2828",
        "b": "#46aaff",
        "t": "#8a5028",     # trunk
    },
)

# The big one, for the countdown. Same idea at twice the height, with a strand
# of lights wound round it rather than a few baubles.
BIG_TREE = Sprite(
    rows=(
        ".......y.......",
        "......yyy......",
        ".......y.......",
        ".......g.......",
        "......ggg......",
        ".....ggrgg.....",
        "....ggggggg....",
        "......ggg......",
        ".....ggggg.....",
        "....gbggggg....",
        "...ggggggyggg..",
        ".....ggggg.....",
        "....ggggggg....",
        "...ggrgggggg...",
        "..gggggggggbg..",
        ".gggygggggggg..",
        "....ggggggg....",
        "...gggggggrgg..",
        "..gggbggggggg..",
        ".gggggggggyggg.",
        "ggggrgggggggggg",
        "......ttt......",
        "......ttt......",
        "....kkkkkkk....",
        ".....kkkkk.....",
    ),
    palette={
        "y": "#ffd23c",
        "g": "#1e9a46",
        "r": "#ff2828",
        "b": "#46aaff",
        "t": "#8a5028",
        "k": "#b42828",     # a red pot
    },
)

# A sprig of holly: two spiky leaves splayed down and out, three berries where
# they meet. The notches along the leaf edges are the whole difference between
# holly and any other leaf.
HOLLY = Sprite(
    rows=(
        "....rr.rr....",
        "#.#.rr.rr.#.#",
        "####..r..####",
        ".####rrr####.",
        "#.####r####.#",
        "..#.##.##.#..",
    ),
    palette={"#": "#169a3c", "r": "#ff2828"},
)

# A glass bauble: a gold cap and loop, a body, one highlight up and to the left.
# The highlight is the only thing that says glass rather than ball.
ORNAMENT = Sprite(
    rows=(
        "...y...",
        "..yyy..",
        ".rrrrr.",
        "rWrrrrr",
        "rWrrrrr",
        "rrrrrrr",
        "rrrrrrd",
        ".rrrdd.",
        "..ddd..",
    ),
    palette={"y": "#ffd23c", "r": "#e62828", "W": "#ffb4b4", "d": "#a01818"},
)

# A candy cane. The stripes run on the diagonal: horizontal ones make it a
# barber's pole.
CANDY_CANE = Sprite(
    rows=(
        "..wrrw..",
        ".rw..rw.",
        "rw....wr",
        "wr....rr",
        "rr.....w",
        "ww......",
        "wr......",
        "rr......",
        "rw......",
        "ww......",
        "wr......",
    ),
    palette={"r": "#ff2828", "w": "#e6e6e6"},
)

# Snow, in two sizes. Six-armed would be right and does not survive 7px, so it
# is eight -- which at this size nobody counts.
SNOWFLAKE = Sprite(
    rows=(
        "...#...",
        ".#.#.#.",
        "..###..",
        "###.###",
        "..###..",
        ".#.#.#.",
        "...#...",
    ),
    palette={"#": "#cfe4ff"},
)

SNOWFLAKE_SMALL = Sprite(
    rows=(
        "#.#",
        ".#.",
        "#.#",
    ),
    palette={"#": "#cfe4ff"},
)

STAR = Sprite(
    rows=(
        "..#..",
        ".###.",
        "#####",
        ".###.",
        ".#.#.",
    ),
    palette={"#": "#ffd23c"},
)

# A present: red paper, gold ribbon both ways, a bow on top.
PRESENT = Sprite(
    rows=(
        ".yy.yy.",
        "..yyy..",
        "rrryrrr",
        "rrryrrr",
        "yyyyyyy",
        "rrryrrr",
        "rrryrrr",
        "rrryrrr",
    ),
    palette={"r": "#e62828", "y": "#ffd23c"},
)

# The toe has to point sideways and the cuff has to be white, or it is a red
# sock.
STOCKING = Sprite(
    rows=(
        "wwwww...",
        "wwwww...",
        ".rrrr...",
        ".rrrr...",
        ".rrrr...",
        ".rrrrr..",
        ".rrrrrrr",
        "..rrrrrr",
        "...rrrr.",
    ),
    palette={"w": "#e6e6e6", "r": "#e62828"},
)

BELL = Sprite(
    rows=(
        "rr...rr",
        ".rrgrr.",
        "..yyy..",
        ".yyyyy.",
        ".yyyyy.",
        ".yyyyy.",
        "yyyyyyy",
        "...o...",
    ),
    palette={"y": "#ffc832", "r": "#ff2828", "g": "#169a3c", "o": "#b48c1e"},
)

GINGERBREAD = Sprite(
    rows=(
        "..bbb..",
        ".bwbwb.",
        "..bbb..",
        "bbbbbbb",
        "b.bwb.b",
        "..bbb..",
        "..bwb..",
        ".bb.bb.",
        "bb...bb",
    ),
    palette={"b": "#b4641e", "w": "#f0e6dc"},
)

# Santa, head and shoulders. The hat flops to one side with its bobble hanging
# off it, the fur band is a full-width white bar, and the beard takes up more
# of the face than the face does -- those three are what read as Santa at
# fifteen pixels rather than as a man in a red hat.
SANTA = Sprite(
    rows=(
        ".....rrrrr.....",
        "....rrrrrrrr...",
        "...rrrrrrrrrr..",
        "...rrrrrrrrrrr.",
        "...rrrrrrrr.rrw",
        "..wwwwwwwwww.ww",
        "..wwwwwwwwww...",
        "..ssssssssss...",
        "..ssksssskss...",
        "..spsssssssp...",
        "..wwwwppwwww...",
        ".wwwwwwwwwwww..",
        ".wwwwwwwwwwww..",
        "..wwwwwwwwww...",
        "...wwwwwwww....",
        ".....wwww......",
    ),
    palette={
        "r": "#e62828",
        "w": "#ececec",
        "s": "#f5c3a0",     # face
        "k": "#2a2a46",     # eyes
        "p": "#ff8282",     # cheeks, and the nose under the moustache
    },
)


# A Santa hat on its own, lying the way it would on a table: the band flat, the
# cone rising off it and flopping over to one side, the bobble hanging off the
# tip. The darker red down one side is the fold; without it the cone is a flag.
SANTA_HAT = Sprite(
    rows=(
        ".....rrrr.......",
        "....rrrrrrr.....",
        "...rrrrrrrrrr...",
        "...rrrrrrrdrrr..",
        "..rrrrrrrd..rrd.",
        "..rrrrrrrd...rd.",
        "..rrrrrrrd..www.",
        ".rrrrrrrrrdwwwww",
        ".rrrrrrrrrdwwwww",
        ".rrrrrrrrrd.www.",
        "wwwwwwwwwwww....",
        "wgwwwwgwwwwg....",
        "wwwwwwwwwwww....",
    ),
    palette={"r": "#e62828", "d": "#9c1414", "w": "#ececec", "g": "#b4b4be"},
)

# Two bigger presents, to stand under a tree at the same scale as it. The lid
# overhangs the box by a pixel each side: without the step it is a flag, not a
# box.
GIFT = Sprite(
    rows=(
        "..rrr...rrr..",
        ".r..rr.rr..r.",
        "..rrr.r.rrr..",
        "GGGGGGrGGGGGG",
        "GGGGGGrGGGGGG",
        ".ggggg.ggggg.",
        ".gggggrggggg.",
        ".gggggrggggg.",
        ".rrrrrrrrrrr.",
        ".gggggrggggg.",
        ".gggggrggggg.",
        ".gggggrggggg.",
    ),
    palette={"r": "#ff2828", "G": "#2ab45a", "g": "#1a8c44"},
)

TALL_GIFT = Sprite(
    rows=(
        ".ww.ww...",
        "..www....",
        "BBBBwBBBB",
        "BBBBwBBBB",
        ".bbbwbbb.",
        ".bbbwbbb.",
        ".bbbwbbb.",
        ".wwwwwww.",
        ".bbbwbbb.",
        ".bbbwbbb.",
        ".bbbwbbb.",
        ".bbbwbbb.",
        ".bbbwbbb.",
    ),
    palette={"w": "#e6e6f0", "B": "#5a8cff", "b": "#3264dc"},
)


# --- New Year ----------------------------------------------------------------

def _burst(radius: int, inner: int = 2, sparks: bool = True) -> tuple[str, ...]:
    """A firework: eight spokes from an open centre, brighter at the tips,
    and a lone spark out between each pair.

    Computed, like the web: a burst is geometry, and the diagonals wobble
    when typed. The open centre matters for the same reason the web's hub
    does -- carried all the way in, the spokes merge into a blob and it reads
    as a flower. The sparks sit out at the rim, not part way along: part way,
    they fill the gaps and the burst turns to a checkerboard.
    """
    size = radius * 2 + 1
    grid = [["."] * size for _ in range(size)]
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        reach = radius if dx == 0 or dy == 0 else round(radius * 0.72)
        for r in range(inner, reach + 1):
            grid[radius + dy * r][radius + dx * r] = "b" if r == reach else "a"
    if sparks:
        import math
        for k in range(8):
            angle = math.pi / 8 + k * math.pi / 4
            x = radius + round(math.cos(angle) * (radius - 0.6))
            y = radius + round(math.sin(angle) * (radius - 0.6))
            grid[y][x] = "b"
    return tuple("".join(row) for row in grid)


_BURST = _burst(6)
_BURST_SMALL = _burst(3, inner=1, sparks=False)

FIREWORK = Sprite(rows=_BURST, palette={"a": "#ffa01e", "b": "#ffe678"})
FIREWORK_PINK = Sprite(rows=_BURST, palette={"a": "#ff3ca0", "b": "#ffb4dc"})
FIREWORK_BLUE = Sprite(rows=_BURST, palette={"a": "#3c8cff", "b": "#b4e6ff"})
SPARK = Sprite(rows=_BURST_SMALL, palette={"a": "#ffc832", "b": "#fff0b4"})
GLINT = Sprite(rows=(".b.", "bab", ".b."), palette={"a": "#ffc832", "b": "#fff0b4"})

# A champagne flute. The bubbles are what say champagne rather than beer; the
# long stem is what says flute rather than tumbler.
CHAMPAGNE = Sprite(
    rows=(
        "s...s",
        "s.w.s",
        "syyws",
        "sywys",
        "syyys",
        ".sys.",
        "..s..",
        "..s..",
        "..s..",
        ".sss.",
    ),
    palette={"s": "#b4c8dc", "y": "#ffd23c", "w": "#fff8dc"},
)

# The bottle, cork just out with the foam coming after it.
CHAMPAGNE_BOTTLE = Sprite(
    rows=(
        "..c...",
        "..c...",
        ".w.w..",
        "..ww..",
        "..gg..",
        "..gg..",
        ".gggg.",
        "gggggg",
        "gGgggg",
        "gGLLgg",
        "gGLLgg",
        "gGgggg",
        "gggggg",
        "gggggg",
    ),
    palette={"c": "#c8a064", "w": "#f0f0f0", "g": "#1e7846",
             "G": "#3caa6e", "L": "#ffd23c"},
)

# A party hat: a striped cone with a bobble. The stripes run across, so the
# cone is clearly a cone and not a triangle of one colour.
PARTY_HAT = Sprite(
    rows=(
        "...yy...",
        "...yy...",
        "...mm...",
        "...pp...",
        "..mmmm..",
        "..pppp..",
        ".mmmmmm.",
        ".pppppp.",
        "mmmmmmmm",
        "yyyyyyyy",
    ),
    palette={"y": "#ffd23c", "m": "#ff3ca0", "p": "#a050ff"},
)

# Midnight: both hands straight up, which is the only time they overlap
# exactly. A clock face at any other time is just a clock.
MIDNIGHT = Sprite(
    rows=(
        "...wwwww...",
        "..w..h..w..",
        ".w...h...w.",
        "w....h....w",
        "w.y..h..y.w",
        "w....o....w",
        "w.........w",
        "w.y.....y.w",
        ".w.......w.",
        "..w..y..w..",
        "...wwwww...",
    ),
    palette={"w": "#ffd23c", "h": "#f0f0f0", "o": "#ff3ca0", "y": "#a08c50"},
)

# --- A Christmas Story -------------------------------------------------------
#
# The leg lamp in the front window and the Red Ryder under the tree.

# The major award. The shade is lit from inside, so it is the brightest thing
# on the panel, with its fringe along the bottom edge; below it, the fishnet
# leg -- skin and mesh in a checker, which is what makes it a stocking rather
# than a brown stick -- thigh, knee, calf, ankle, then the black stiletto
# standing on the base. Without the calf it is a table leg.
LEG_LAMP = Sprite(
    rows=(
        ".....kkk.....",
        "....sssss....",
        "...sssssss...",
        "...sssSsss...",
        "..ssssSssss..",
        "..sssssssss..",
        ".sssssssssss.",
        ".sssssssssss.",
        "sssssssssssss",
        "f.f.f.f.f.f.f",
        "....LnLnL....",
        "....nLnLn....",
        "....LnLnL....",
        ".....LnLn....",
        ".....nLnL....",
        ".....LnL.....",
        ".....nLn.....",
        ".....LnLn....",
        ".....nLnL....",
        ".....LnLn....",
        "......LnL....",
        "......nL.....",
        "......KK.....",
        "......KKKK...",
        "......K.KKKK.",
        "......K......",
        "...bbbbbbb...",
        "..bBBBBBBBb..",
    ),
    palette={
        "k": "#8a6a2a",     # finial
        "s": "#ffd98a",     # the shade, lit
        "S": "#fff4d0",     # the bulb showing through
        "f": "#d89a3a",     # fringe
        "L": "#e8b48c",     # leg
        "n": "#3a2418",     # the fishnet over it
        "K": "#6a6a78",     # the shoe: black, but black is invisible on an unlit panel
        "b": "#4a4a52",     # base
        "B": "#7a7a84",     # its top edge, catching the light
    },
)


# An official Red Ryder carbine-action two-hundred-shot range model air
# rifle, pointing right. The lever loop under the receiver is what makes it a
# Red Ryder rather than any rifle; the brass saddle ring and the brand in the
# stock are there because Ralphie would want them.
BB_GUN = Sprite(
    rows=(
        "...............................s.",
        "........ggggggggggggggggggggggggg",
        "Bww....gggggggWWWWWWWWWWWgggggg..",
        "Bwwwwwwgggyg.WWWWWWWWWWWW........",
        "Bwwrwwwwgggyg....................",
        "Bwwwwwwwwgl...l..................",
        "Bwwwww....l...l..................",
        "...........lll...................",
    ),
    palette={
        "s": "#b0b0b8",     # front sight
        "g": "#8a8a94",     # barrel and receiver
        "W": "#b06a32",     # forend
        "w": "#8e5426",     # stock
        "r": "#e04030",     # the brand burned into it
        "B": "#4a2a14",     # butt plate
        "y": "#e0b040",     # saddle ring
        "l": "#a0a0aa",     # lever
    },
)

# --- Christmas Vacation ------------------------------------------------------
#
# The Griswold house, a moose mug of eggnog, and the squirrel from the tree.

# The house outlined in lights: roof edges, the eave, the windows and the door,
# the bulbs cycling red, green, blue, yellow so a string reads as a string and
# not as a coloured line. The roof and walls are dark on purpose -- the lights
# are the house. Draw it with LIGHTS_OFF as the override and it is the house
# before Clark finds the switch.
GRISWOLD_HOUSE = Sprite(
    rows=(
        "............1............",
        "...........2R3...........",
        "..........4RRR1..cc......",
        ".........2RRRRR3.cc......",
        "........4RRRRRRR1cc......",
        ".......2RRRRRRRRRcc......",
        "......3RRRRRRRRRRR4......",
        ".....1RRRRRRRRRRRRR2.....",
        "....3RRRRRRRRRRRRRRR4....",
        "...1RRRRRRRRRRRRRRRRR2...",
        "..3RRRRRRRRRRRRRRRRRRR4..",
        ".1RRRRRRRRRRRRRRRRRRRRR2.",
        "3412341234123412341234123",
        "..wwwwwwwwwwwwwwwwwwwww..",
        "..ww42424wwwwwww42424ww..",
        "..ww2YYY3w41234w2YYY3ww..",
        "..ww4YYY1w2DDD3w4YYY1ww..",
        "..ww2YYY3w4DDD1w2YYY3ww..",
        "..ww13131w2DDD3w13131ww..",
        "..wwwwwwww4DDD1wwwwwwww..",
        "..wwwwwwww2DDD3wwwwwwww..",
        "SSSSSSSSSSSSSSSSSSSSSSSSS",
    ),
    palette={
        "1": "#ff2828",     # the bulbs
        "2": "#28d250",
        "3": "#3c8cff",
        "4": "#ffd23c",
        "R": "#3a2c34",     # roof
        "c": "#7a3a2a",     # chimney
        "w": "#4a3e38",     # walls
        "Y": "#e0b050",     # windows, lit from inside
        "D": "#6a2a1e",     # door
        "S": "#c8d2e6",     # snow
    },
)

# Every bulb dark, and the windows too: what the house looks like until the
# extension cords meet.
LIGHTS_OFF = {"1": "#3a3a3a", "2": "#3a3a3a", "3": "#3a3a3a", "4": "#3a3a3a",
              "Y": "#5a4a30"}


# The moose mug: clear glass, the way they are in the film -- a light blue
# outline and nothing else where the glass is empty, so the antlers are
# drawn in glass too, hollow. The body is full of eggnog, cream with a
# frothy top and a fleck or two of nutmeg, and the moose's face is pressed
# into the glass: eyes and a broad snout showing as darker shapes in the
# nog. A glint down one side is what makes it glass rather than a cream
# blob with a blue border.
MOOSE_MUG = Sprite(
    rows=(
        "o.o.o.....o.o.o.",
        "ogogo.....ogogo.",
        ".oggo.....oggo..",
        "..oog.....goo...",
        "..ooooooooooo...",
        "..ofnfffffnfooo.",
        "..oweKeeeKeeo.o.",
        "..oweeeeeeeeo..o",
        "..oweeeeeeeeo..o",
        "..oweeEEEEeeo..o",
        "..oweEeeeeEeo..o",
        "..oweEnEEnEeo.o.",
        "..oweeEEEEeeooo.",
        "..oweeeeeeeeo...",
        "...oeeeeeeeo....",
        "....ooooooo.....",
    ),
    palette={
        "o": "#9ad4f0",     # the glass's edge
        "g": "#3a5868",     # empty glass: the antlers, faintly there
        "w": "#e8f8ff",     # a glint down the side
        "f": "#fff6dc",     # froth on top
        "n": "#a0703c",     # nutmeg
        "e": "#f0e0b0",     # eggnog
        "E": "#c8b480",     # the snout moulded into the glass, in shadow
        "K": "#7a9ab0",     # eyes, likewise
    },
)


# The squirrel, sitting up, tail curled over its back. Small, for setting
# beside a line of text that says SQUIRREL!
SQUIRREL = Sprite(
    rows=(
        "......tt..",
        ".....tttt.",
        "..h..tt.tt",
        ".hhh.t...t",
        "hkhhbt....",
        ".hhbbbt...",
        "..bbbbt...",
        "..bbbbb...",
        ".ff..ff...",
    ),
    palette={
        "h": "#9a7a5a",     # head
        "k": "#101010",     # eye
        "b": "#8a6a4a",     # body
        "t": "#b0906a",     # tail, lighter so it stands off the body
        "f": "#6a4a30",     # feet
    },
)

# --- Elf ------------------------------------------------------------------------
#
# Buddy, and the maple syrup he puts on everything.

# Buddy the Elf: the pointed green hat flopping to one side over a white fur
# band, green tunic with a black belt and gold buckle, yellow tights. The
# yellow legs are what make him Buddy rather than any elf -- an elf in green
# tights is just a shelf ornament.
BUDDY = Sprite(
    rows=(
        "..........H..",
        ".........HH..",
        "........HHH..",
        ".......HHH...",
        "......HHHH...",
        ".....HHHHH...",
        "....HHHHHH...",
        "...WWWWWWWW..",
        "....hssssh...",
        "....skssks...",
        "....ssssss...",
        "....mssssm...",
        ".....mmmm....",
        "...WGGGGGW...",
        "..GGGGGGGGG..",
        ".GGGGGGGGGGG.",
        ".GGGGGGGGGGG.",
        ".GGbbbYbbbGG.",
        ".sGGGGGGGGGs.",
        "..GGGGGGGGG..",
        ".GGGGGGGGGGG.",
        "...yyy.yyy...",
        "...yyy.yyy...",
        "...yyy.yyy...",
        "...yyy.yyy...",
        "..dddd.dddd..",
    ),
    palette={
        "H": "#2e9e46",     # hat
        "W": "#f4f4f0",     # fur band and collar
        "h": "#8a5a2a",     # hair
        "s": "#f0c8a0",     # skin
        "k": "#101010",     # eyes
        "m": "#d0403a",     # the smile -- smiling's his favourite
        "G": "#2e9e46",     # tunic
        "b": "#3a3a3a",     # belt: black would vanish on an unlit panel
        "Y": "#ffd23c",     # buckle
        "y": "#ffd23c",     # tights
        "d": "#6a4a2a",     # shoes
    },
)


# A bottle of maple syrup: red cap, amber glass, a cream label with a red
# leaf. The leaf is what makes it syrup rather than beer.
MAPLE_SYRUP = Sprite(
    rows=(
        "...rr...",
        "...rr...",
        "...aa...",
        "..aaaa..",
        ".AaaaaA.",
        "AaaaaaaA",
        "AaLLLLaA",
        "AaLllLaA",
        "AaLLLLaA",
        "AaaaaaaA",
        "AaaaaaaA",
        ".AAAAAA.",
    ),
    palette={
        "r": "#d0302a",     # cap
        "a": "#d07a20",     # syrup through the glass
        "A": "#8a4a12",     # the glass's edge, darker
        "L": "#f0e6c8",     # label
        "l": "#c0392b",     # the leaf on it
    },
)


SPRITES: dict[str, Sprite] = {
    "sweatpants": SWEATPANTS,
    "spiderweb": SPIDERWEB,
    "maple": MAPLE_LEAF,
    "oak": OAK_LEAF,
    "leaf": LEAF_SPECK,
    "pumpkin": PUMPKIN,
    "candycorn": CANDY_CORN,
    "turkey": TURKEY,
    "pie": PUMPKIN_PIE,
    "acorn": ACORN,
    "snitch": SNITCH,
    "candle": FLOATING_CANDLE,
    "gryffindor": GRYFFINDOR_BANNER,
    "slytherin": SLYTHERIN_BANNER,
    "ravenclaw": RAVENCLAW_BANNER,
    "hufflepuff": HUFFLEPUFF_BANNER,
    "tree": XMAS_TREE,
    "bigtree": BIG_TREE,
    "holly": HOLLY,
    "ornament": ORNAMENT,
    "candycane": CANDY_CANE,
    "snowflake": SNOWFLAKE,
    "flake": SNOWFLAKE_SMALL,
    "star": STAR,
    "present": PRESENT,
    "stocking": STOCKING,
    "bell": BELL,
    "gingerbread": GINGERBREAD,
    "santa": SANTA,
    "santahat": SANTA_HAT,
    "gift": GIFT,
    "tallgift": TALL_GIFT,
    "firework": FIREWORK,
    "firework-pink": FIREWORK_PINK,
    "firework-blue": FIREWORK_BLUE,
    "spark": SPARK,
    "glint": GLINT,
    "champagne": CHAMPAGNE,
    "bottle": CHAMPAGNE_BOTTLE,
    "partyhat": PARTY_HAT,
    "midnight": MIDNIGHT,
    "leglamp": LEG_LAMP,
    "bbgun": BB_GUN,
    "griswold": GRISWOLD_HOUSE,
    "moosemug": MOOSE_MUG,
    "squirrel": SQUIRREL,
    "buddy": BUDDY,
    "syrup": MAPLE_SYRUP,
}

# For the house scene: each house's banner and the colour its name is set in.
HOUSES: dict[str, tuple[Sprite, str]] = {
    "gryffindor": (GRYFFINDOR_BANNER, "#d3a625"),
    "slytherin": (SLYTHERIN_BANNER, "#aaaaaa"),
    "ravenclaw": (RAVENCLAW_BANNER, "#946b2d"),
    "hufflepuff": (HUFFLEPUFF_BANNER, "#ecb939"),
}


def get_sprite(name: str) -> Sprite | None:
    return SPRITES.get(str(name).strip().lower())


def draw_sprite(canvas, sprite: Sprite, x: int, y: int,
                override: dict[str, str] | None = None, scale: int = 1) -> int:
    """Paste a sprite. Returns the width drawn."""
    scale = max(1, int(scale))
    for row_index, row in enumerate(sprite.rows):
        for col_index, ch in enumerate(row):
            color = sprite.color_for(ch, override)
            if color is None:
                continue
            if scale == 1:
                canvas.pixel(x + col_index, y + row_index, color)
            else:
                canvas.fill_rect(x + col_index * scale, y + row_index * scale,
                                 scale, scale, color)
    return sprite.width * scale
