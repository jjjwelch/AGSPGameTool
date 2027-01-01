"""Writes Controls.txt: every game's built-in layout (what the Controls tab starts from), for each kind of pad.
Run:  python app/make_controls_txt.py   (from the tool's folder; it rewrites Controls.txt next to README.txt)"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import controls

NAMES = [('sm64', "Super Mario 64"), ('bk', "Banjo-Kazooie"), ('dkr', "Diddy Kong Racing"), ('mk64', "Mario Kart 64"),
         ('sf64', "Star Fox 64"), ('ssb', "Super Smash Bros."), ('remix', "Smash Remix"), ('oot', "Ocarina of Time"), ('mm', "Majora's Mask"), ('ge', "GoldenEye 007"), ('doom64', "Doom 64")]

def main():
    out = ["Built-in controls",
           "=================",
           "What each game does with no buttons.txt next to it, for each kind of pad. The Controls tab starts from the same",
           "layouts and writes a buttons.txt when you change them (its \"Show as text...\" button prints one game like this).",
           "Hold the Home / PS / Xbox button about a second to leave a game; it cannot be mapped.",
           "Some games add extras of their own on top of these (the Smash flick, Mario's Puppycam camera): see the game's README.txt.",
           ""]
    for k, n in NAMES:
        out.append(controls.layout_text(k, controls.default_sections(k), title="== %s ==" % n))
    open(os.path.join(here, '..', 'Controls.txt'), 'w', newline='\r\n').write("\n".join(out))

if __name__ == '__main__':
    main()
