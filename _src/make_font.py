"""Make fonts/overpass-abr.woff2: Overpass, weights 400 to 800, only the characters this site uses.

Run it only to add characters. It needs: pip install fonttools brotli
Source: npm package @fontsource-variable/overpass 5.3.1, file files/overpass-latin-wght-normal.woff2
    python3 _src/make_font.py <source.woff2> fonts/overpass-abr-2.woff2
Always give the new file a new name and change it in css/site.css and _src/build.py: browsers keep fonts for a year.
"""
import os
import sys

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

source, target = sys.argv[1:3]
font = instancer.instantiateVariableFont(TTFont(source), {"wght": (400, 400, 800)})
options = subset.Options()
options.flavor, options.hinting = "woff2", False
options.layout_features = ["kern", "liga", "tnum", "lnum", "ccmp", "mark"]
options.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
# The middle dot is left out on purpose: this typeface closes the space after it.
characters = "".join(map(chr, range(0x20, 0x7F))) + "\u00a0©®°½é×–—‘’“”…•›‹−"
subsetter = subset.Subsetter(options)
subsetter.populate(text=characters)
subsetter.subset(font)
font.flavor = "woff2"
font.save(target)
print(os.path.getsize(target), "bytes")
