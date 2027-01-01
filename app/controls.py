"""Button remapping data for the Controls tab: the N64 buttons each game reads, the physical buttons of each pad
(with the pictures and icons in data/controls), the layout every game has built in, and buttons.txt.

buttons.txt (read by the games; see padmap.h) has three sections, one per kind of pad:
  [console]  the console's own pad   (numbered buttons j0..j63 and the hat hu hd hl hr)
  [ps4]      a PlayStation 4 pad     (numbered buttons: this console's kernel numbers them in the old HID order)
  [pad]      every other pad SDL knows as a game controller (Xbox, Switch Pro, ...): a b x y lb rb lt rt ...
A line  name = source source ...  puts those pad buttons on that N64 button; a source of the form  j7+hu  is a chord
(both held).  A game without a buttons.txt keeps its built-in layout. """

# ---- the N64 buttons: the order is buttons.txt's  (NAMES holds a name for every button any game uses)
ACTIONS = ['a', 'b', 'z', 'l', 'r', 'start', 'cu', 'cd', 'cl', 'cr', 'du', 'dd', 'dl', 'dr', 'sel', 'trot', 'barge']
NAMES = {'a': "A", 'b': "B", 'z': "Z", 'l': "L", 'r': "R", 'start': "Start",
         'cu': "C-Up", 'cd': "C-Down", 'cl': "C-Left", 'cr': "C-Right",
         'x': "X", 'y': "Y", 'white': "White", 'black': "Black", 'back': "Back", 'lt': "Left trigger", 'rt': "Right trigger", 'ls': "Left stick click", 'rs': "Right stick click",
         'du': "D-Pad Up", 'dd': "D-Pad Down", 'dl': "D-Pad Left", 'dr': "D-Pad Right", 'sel': "Select (extra)",
         'trot': "Talon Trot (extra)", 'barge': "Beak Barge (extra)"}
STD = ['a', 'b', 'z', 'l', 'r', 'start', 'cu', 'cd', 'cl', 'cr', 'du', 'dd', 'dl', 'dr']

# Doom 64 is written for an Xbox pad: its "buttons" are that pad's, in this order (buttons.txt names them the same)
DOOM_ORDER = ['a', 'b', 'x', 'y', 'white', 'black', 'back', 'start', 'lt', 'rt', 'ls', 'rs', 'du', 'dd', 'dl', 'dr']
LABELS = {'doom64': {'a': "A", 'b': "B", 'x': "X", 'y': "Y", 'white': "White (left shoulder)", 'black': "Black (right shoulder)",
                     'back': "Back", 'start': "Start", 'lt': "Left trigger", 'rt': "Right trigger",
                     'ls': "Left stick click", 'rs': "Right stick click",
                     'du': "D-Pad Up", 'dd': "D-Pad Down", 'dl': "D-Pad Left", 'dr': "D-Pad Right"}}
def label(game, a):
    return LABELS.get(game, {}).get(a) or NAMES[a]

# which of them each game reads, and what a few of them do there (only what is certain)
GAME_ACTIONS = {
    'sm64': (['a', 'b', 'z', 'l', 'r', 'start', 'cu', 'cd', 'cl', 'cr'], {'a': "jump", 'b': "punch / dive", 'z': "crouch / ground pound", 'start': "pause"}),
    'sf64': (['a', 'b', 'z', 'l', 'r', 'start', 'cu', 'cd', 'cl', 'cr'], {'a': "shoot", 'b': "bomb", 'start': "pause"}),
    'ssb':  (STD + ['sel'], {'a': "attack", 'b': "special", 'z': "shield", 'r': "grab", 'start': "pause", 'cu': "jump (A in menus)", 'cd': "jump",
                             'sel': "smash attack (attack + a stick flick the way you hold, or face)"}),
    'remix': (STD + ['sel'], {'a': "attack", 'b': "special", 'z': "shield", 'r': "grab", 'l': "taunt", 'start': "pause", 'cu': "jump (A in menus)", 'cd': "jump",
                              'sel': "smash attack (attack + a stick flick the way you hold, or face)"}),
    'dkr':  (STD + ['sel'], {'a': "accelerate", 'b': "brake / reverse", 'start': "pause", 'sel': "menu"}),
    'bk':   (STD + ['sel', 'trot', 'barge'], {'a': "jump", 'b': "attack", 'z': "crouch", 'start': "pause", 'sel': "tap: camera menu", 'r': "camera behind Banjo",
                             'trot': "for as long as it is held", 'barge': "R while flying or swimming"}),
    'mk64': (STD + ['sel'], {'a': "accelerate", 'b': "brake", 'start': "pause", 'sel': "extra"}),
    'mm':   (['a', 'b', 'z', 'l', 'r', 'start', 'cu', 'cd', 'cl', 'cr', 'du', 'dd', 'dl', 'dr', 'sel'], {'a': "action", 'b': "sword", 'z': "target", 'start': "pause"}),
    'oot':  (['a', 'b', 'z', 'l', 'r', 'start', 'cu', 'cd', 'cl', 'cr', 'du', 'dd', 'dl', 'dr', 'sel'], {'a': "action", 'b': "sword", 'z': "target", 'start': "pause"}),
    'ge':   (STD + ['sel'], {'a': "next weapon", 'b': "use / reload", 'z': "fire", 'l': "aim", 'r': "aim", 'start': "watch / pause"}),
    'doom64': (DOOM_ORDER, {'a': "use", 'x': "previous weapon", 'y': "next weapon", 'white': "previous weapon", 'black': "next weapon",
                            'back': "automap", 'start': "pause", 'lt': "run", 'rt': "fire", 'rs': "use"}),
}

# ---- the pads: kind -> buttons.txt section, picture, and every button you can put on an N64 button.
# spot: (id, label, token, icon, x, y)   x, y: where it is on the picture (None: only in the list under it)
#   token: what buttons.txt calls it (None: no number known, you type it)
PADS = ['console', 'ps', 'xbox', 'switch']
PAD = {
    'console': dict(name="Console's own pad (stock joystick)", section='console', image='pic_console.png', icons=None),
    'ps': dict(name="PlayStation 4 / 5 pad", section='ps4', image='pic_ps.png', icons='ps'),
    'xbox': dict(name="Xbox pad (and other standard pads)", section='pad', image='pic_xbox.png', icons='xbox'),
    'switch': dict(name="Nintendo Switch Pro pad", section='pad', image='pic_switch.png', icons='switch'),
}
_DPAD = lambda p: [("du", "D-pad up", 'du', p + '_dpad_up'), ("dd", "D-pad down", 'dd', p + '_dpad_down'),
                   ("dl", "D-pad left", 'dl', p + '_dpad_left'), ("dr", "D-pad right", 'dr', p + '_dpad_right')]

SPOTS = {
    'console': [
        ("bottom", "A button", 'j1', None, 284, 374), ("left", "B (top of stick)", 'j3', None, 274, 40),
        ("l", "Menu (L bumper)", 'j17', None, 216, 467), ("r", "Trigger (R bumper)", 'j0', None, 252, 132),
        ("start", "Start", 'j6', None, 326, 251), ("select", "Select", 'j7', None, 356, 263),
        ("hu", "Stick up", 'hu', None, 276, 276), ("hd", "Stick down", 'hd', None, 276, 346),
        ("hl", "Stick left", 'hl', None, 214, 310), ("hr", "Stick right", 'hr', None, 344, 310),
    ],
    'ps': [
        ("cross", "Cross", 'j3', 'ps_cross', 436, 150), ("circle", "Circle", 'j1', 'ps_circle', 470, 116),
        ("square", "Square", 'j0', 'ps_square', 402, 116), ("triangle", "Triangle", 'j14', 'ps_triangle', 434, 80),
        ("l1", "L1", 'j8', 'ps_l1', None, None), ("r1", "R1", 'j9', 'ps_r1', None, None),
        ("l2", "L2 (trigger)", 'lt', 'ps_l2', None, None), ("r2", "R2 (trigger)", 'rt', 'ps_r2', None, None),
        ("share", "Share / Create", 'j6', 'ps_share', 190, 68), ("options", "Options", 'j7', 'ps_options', 384, 68),
        ("l3", "Left stick click", 'j10', 'ps_left_stick_click', 210, 185), ("r3", "Right stick click", 'j11', 'ps_right_stick_click', 356, 185),
        ("du", "D-pad up", 'j16', 'ps_dpad_up', 138, 92), ("dd", "D-pad down", 'j19', 'ps_dpad_down', 138, 142),
        ("dl", "D-pad left", 'j17', 'ps_dpad_left', 112, 118), ("dr", "D-pad right", 'j18', 'ps_dpad_right', 164, 118),
        ("lsu", "Left stick up", 'lsu', 'ps_left_stick', None, None), ("lsd", "Left stick down", 'lsd', 'ps_left_stick', None, None),
        ("lsl", "Left stick left", 'lsl', 'ps_left_stick', None, None), ("lsr", "Left stick right", 'lsr', 'ps_left_stick', None, None),
        ("rsu", "Right stick up", 'rsu', 'ps_right_stick', None, None), ("rsd", "Right stick down", 'rsd', 'ps_right_stick', None, None),
        ("rsl", "Right stick left", 'rsl', 'ps_right_stick', None, None), ("rsr", "Right stick right", 'rsr', 'ps_right_stick', None, None),
    ],
    'xbox': [
        ("a", "A", 'a', 'xbox_a', 404, 168), ("b", "B", 'b', 'xbox_b', 436, 136),
        ("x", "X", 'x', 'xbox_x', 370, 136), ("y", "Y", 'y', 'xbox_y', 404, 104),
        ("lb", "LB", 'lb', 'xbox_lb', None, None), ("rb", "RB", 'rb', 'xbox_rb', None, None),
        ("lt", "LT (trigger)", 'lt', 'xbox_lt', None, None), ("rt", "RT (trigger)", 'rt', 'xbox_rt', None, None),
        ("back", "View", 'back', 'xbox_windows', 246, 132), ("start", "Menu", 'start', 'xbox_menu', 314, 132),
        ("ls", "Left stick click", 'ls', 'xbox_left_stick_click', 152, 140), ("rs", "Right stick click", 'rs', 'xbox_right_stick_click', 326, 212),
        ("du", "D-pad up", 'du', 'xbox_dpad_up', 220, 188), ("dd", "D-pad down", 'dd', 'xbox_dpad_down', 220, 236),
        ("dl", "D-pad left", 'dl', 'xbox_dpad_left', 196, 212), ("dr", "D-pad right", 'dr', 'xbox_dpad_right', 244, 212),
        ("lsu", "Left stick up", 'lsu', 'xbox_left_stick', None, None), ("lsd", "Left stick down", 'lsd', 'xbox_left_stick', None, None),
        ("lsl", "Left stick left", 'lsl', 'xbox_left_stick', None, None), ("lsr", "Left stick right", 'lsr', 'xbox_left_stick', None, None),
        ("rsu", "Right stick up", 'rsu', 'xbox_right_stick', None, None), ("rsd", "Right stick down", 'rsd', 'xbox_right_stick', None, None),
        ("rsl", "Right stick left", 'rsl', 'xbox_right_stick', None, None), ("rsr", "Right stick right", 'rsr', 'xbox_right_stick', None, None),
    ],
    # (an SDL pad's buttons are named by position, so the Switch's bottom button, B, is "a", its right one, A, is "b")
    'switch': [
        ("b", "B (bottom)", 'a', 'switch_b', 402, 148), ("a", "A (right)", 'b', 'switch_a', 428, 122),
        ("y", "Y (left)", 'x', 'switch_y', 374, 122), ("x", "X (top)", 'y', 'switch_x', 402, 96),
        ("l", "L", 'lb', 'switch_lb', None, None), ("r", "R", 'rb', 'switch_rb', None, None),
        ("zl", "ZL (trigger)", 'lt', 'switch_lt', None, None), ("zr", "ZR (trigger)", 'rt', 'switch_rt', None, None),
        ("minus", "- (Minus)", 'back', 'switch_minus', 192, 70), ("plus", "+ (Plus)", 'start', 'switch_plus', 370, 70),
        ("ls", "Left stick click", 'ls', 'switch_left_stick_click', 158, 122), ("rs", "Right stick click", 'rs', 'switch_right_stick_click', 402, 212),
        ("du", "D-pad up", 'du', 'switch_up', 160, 188), ("dd", "D-pad down", 'dd', 'switch_down', 160, 240),
        ("dl", "D-pad left", 'dl', 'switch_left', 132, 214), ("dr", "D-pad right", 'dr', 'switch_right', 186, 214),
        ("lsu", "Left stick up", 'lsu', 'switch_left_stick', None, None), ("lsd", "Left stick down", 'lsd', 'switch_left_stick', None, None),
        ("lsl", "Left stick left", 'lsl', 'switch_left_stick', None, None), ("lsr", "Left stick right", 'lsr', 'switch_left_stick', None, None),
        ("rsu", "Right stick up", 'rsu', 'switch_right_stick', None, None), ("rsd", "Right stick down", 'rsd', 'switch_right_stick', None, None),
        ("rsl", "Right stick left", 'rsl', 'switch_right_stick', None, None), ("rsr", "Right stick right", 'rsr', 'switch_right_stick', None, None),
    ],
}
# what the Home / Guide / PS / touch pad / capture buttons are: not mappable
RESERVED = "Hold the console's Home button, or a pad's PS / Xbox / Home button, for about a second to leave a game; those buttons cannot be mapped."

def token_label(pad, tok):
    """a source ('j7+hu') as words, for this pad"""
    by = {s[2]: s[1] for s in SPOTS[pad] if s[2]}
    parts = []
    for t in tok.split('+'):
        if t in by: parts.append(by[t])
        elif t.startswith('j') and t[1:].isdigit(): parts.append("button %s" % t[1:])
        else: parts.append(t)
    return " + ".join(parts)

# ---- the layout each game has built in (what it does with no buttons.txt), per section: {action: "source source"}
def _cat(*ds):
    out = {}
    for d in ds: out.update(d)
    return out

_DP = {'du': 'du', 'dd': 'dd', 'dl': 'dl', 'dr': 'dr'}
_PSDP = {'du': 'j16', 'dd': 'j19', 'dl': 'j17', 'dr': 'j18'}      # a PlayStation pad's D-pad on this kernel: buttons 16..19
_HAT = {'du': 'hu', 'dd': 'hd', 'dl': 'hl', 'dr': 'hr'}
_RS = {'cl': 'rsl', 'cr': 'rsr'}

def _defaults():
    D = {}
    # Banjo-Kazooie and Ocarina of Time
    for g in ('bk', 'oot', 'mm'):
        D[g] = {
            'pad': dict(_cat({'a': 'a', 'b': 'x', 'z': 'lt rt', 'r': 'lb rb', 'start': 'start', 'sel': 'back',
                              'cu': 'y rsu', 'cd': 'b rsd'}, _RS, _DP), stick='left'),
            'ps4': dict(_cat({'a': 'j3', 'b': 'j0', 'z': 'lt rt', 'r': 'j8 j9', 'start': 'j7', 'sel': 'j6',
                              'cu': 'j14 rsu', 'cd': 'j1 rsd'}, _RS, _PSDP), stick='left'),
            'console': dict(_cat({'a': 'j1', 'b': 'j3', 'r': 'j17', 'z': 'j0', 'start': 'j6',
                                  'cu': 'hu+j7', 'cd': 'hd+j7', 'cl': 'hl+j7', 'cr': 'hr+j7'}, _HAT), stick='hat'),
        }
    # Banjo-Kazooie only: L1 is the Talon Trot, R1 the Beak Barge, R is the right stick's click
    D['bk']['pad'].update({'trot': 'lb', 'barge': 'rb', 'r': 'rs'})
    D['bk']['ps4'].update({'trot': 'j8', 'barge': 'j9', 'r': 'j11'})
    D['mk64'] = {
        'pad': dict(_cat({'a': 'a', 'b': 'x', 'z': 'lt rt', 'l': 'lb', 'r': 'rb', 'start': 'start', 'sel': 'back',
                          'cu': 'y rsu', 'cd': 'b rsd'}, _RS, _DP), stick='left'),
        'ps4': dict(_cat({'a': 'j3', 'b': 'j0', 'z': 'lt rt', 'l': 'j8', 'r': 'j9', 'start': 'j7', 'sel': 'j6',
                          'cu': 'j14 rsu', 'cd': 'j1 rsd'}, _RS, _PSDP), stick='left'),
        'console': dict(_cat({'a': 'j1', 'b': 'j3', 'z': 'j17', 'r': 'j0', 'start': 'j6',
                              'cu': 'hu+j7', 'cd': 'hd+j7', 'cl': 'hl+j7', 'cr': 'hr+j7'}, _HAT), stick='hat'),
    }
    # GoldenEye 007: as Mario Kart 64's, the console's own pad apart
    D['ge'] = {'pad': dict(D['mk64']['pad']), 'ps4': dict(D['mk64']['ps4']),
               'console': dict({'a': 'j1', 'b': 'j3', 'z': 'j0', 'r': 'j17', 'start': 'j6', 'cu': 'hu+j7', 'cd': 'hd+j7', 'cl': 'hl+j7', 'cr': 'hr+j7'}, stick='hat')}
    # Super Mario 64 (this port's built-in layout; the right stick turns the Puppycam camera as well as being C buttons)
    D['sm64'] = {
        'pad': dict({'a': 'a', 'b': 'x', 'z': 'lt rt', 'l': 'lb', 'r': 'rb', 'start': 'start',
                     'cu': 'y rsu du', 'cd': 'rsd dd', 'cl': 'rsl dl', 'cr': 'b rsr dr'}, stick='left'),
        'ps4': dict({'a': 'j3', 'b': 'j0', 'z': 'lt rt', 'l': 'j8', 'r': 'j9', 'start': 'j7',
                     'cu': 'j14 rsu j16', 'cd': 'rsd j19', 'cl': 'rsl j17', 'cr': 'j1 rsr j18'}, stick='left'),
        'console': dict({'a': 'j1', 'b': 'j3', 'z': 'j7', 'cl': 'j17', 'cr': 'j0', 'start': 'j6'}, stick='hat'),
    }
    # Star Fox 64: the stick flies the Arwing; the right stick, the D-pad and two face buttons are the C buttons
    D['sf64'] = {
        'pad': dict({'a': 'a', 'b': 'x', 'z': 'lt rt', 'l': 'lb', 'r': 'rb', 'start': 'start',
                     'cu': 'du rsu', 'cd': 'b rsd', 'cl': 'y rsl', 'cr': 'dr rsr'}, stick='left'),
        'ps4': dict({'a': 'j3', 'b': 'j0', 'z': 'lt rt', 'l': 'j8', 'r': 'j9', 'start': 'j7',
                     'cu': 'j16 rsu', 'cd': 'j1 rsd', 'cl': 'j14 rsl', 'cr': 'j18 rsr'}, stick='left'),
        'console': dict({'a': 'j1', 'b': 'j3', 'z': 'j7', 'l': 'j17', 'r': 'j0', 'start': 'j6'}, stick='hat'),
    }
    D['dkr'] = {
        'pad': dict(_cat({'a': 'a', 'b': 'x', 'z': 'b lt lb', 'r': 'rt rb', 'l': 'ls', 'start': 'start', 'sel': 'back',
                          'cu': 'y rsu', 'cd': 'rsd', 'cl': 'rsl', 'cr': 'rsr'}, _DP), stick='left'),
        'ps4': dict(_cat({'a': 'j3', 'b': 'j0', 'z': 'j1 lt j8', 'r': 'rt j9', 'start': 'j7', 'sel': 'j6',
                          'cu': 'j14 rsu', 'cd': 'rsd', 'cl': 'rsl', 'cr': 'rsr'}, _PSDP), stick='left'),
        'console': dict(_cat({'a': 'j1', 'b': 'j3', 'z': 'j17', 'r': 'j0', 'start': 'j6', 'sel': 'j7'}, _HAT), stick='hat'),
    }
    # Doom 64: the built-in layout (Platform/arm/padmap.h, pm_default_text); the left stick walks and strafes, the right one turns
    D['doom64'] = {
        'pad': dict({'a': 'a', 'b': 'b', 'x': 'x', 'y': 'y', 'white': 'lb', 'black': 'rb', 'back': 'back', 'start': 'start',
                     'lt': 'lt', 'rt': 'rt', 'ls': 'ls', 'rs': 'rs'}, **_DP), 
        'ps4': dict({'a': 'j3', 'b': 'j1', 'x': 'j0', 'y': 'j14', 'white': 'j8', 'black': 'j9', 'back': 'j6', 'start': 'j7',
                     'lt': 'lt', 'rt': 'rt'}, **_PSDP),
        'console': dict({'a': 'j1', 'x': 'j17', 'y': 'j3', 'back': 'j7', 'start': 'j6', 'rt': 'j0'}, **_HAT),
    }
    D['doom64']['pad']['stick'] = 'left'; D['doom64']['ps4']['stick'] = 'left'; D['doom64']['console']['stick'] = 'none'
    # Smash: Cross jumps in a match and confirms in menus (C-up), Triangle is the smash attack ('sel': attack plus a stick flick), and the
    # right stick smashes too ('stick2'); the D-pad taunts in a match and picks the costume on the character screen
    D['ssb'] = {
        'pad': dict(_cat({'a': 'x', 'b': 'b', 'z': 'lb rb', 'r': 'lt rt', 'start': 'start', 'cu': 'a', 'sel': 'y'}, _DP), stick='left'),
        'ps4': dict(_cat({'a': 'j0', 'b': 'j1', 'z': 'j8 j9', 'r': 'lt rt', 'start': 'j7', 'cu': 'j3', 'sel': 'j14'}, _PSDP), stick='left'),
        'console': dict(_cat({'a': 'j1', 'b': 'j3', 'z': 'j17', 'r': 'j0', 'start': 'j6'}, _HAT), stick='hat'),
    }
    # Smash Remix: the same ideas, with L2/R2 = Z (shield), L1 = L, R1 = R (grab)  (the port's runtime/platform/padmap_default.inc)
    D['remix'] = {
        'pad': dict(_cat({'a': 'x', 'b': 'b', 'z': 'lt rt', 'l': 'lb', 'r': 'rb', 'start': 'start', 'cu': 'a', 'sel': 'y'}, _DP), stick='left'),
        'ps4': dict(_cat({'a': 'j0', 'b': 'j1', 'z': 'lt rt', 'l': 'j8', 'r': 'j9', 'start': 'j7', 'cu': 'j3', 'sel': 'j14'}, _PSDP), stick='left'),
        'console': dict(_cat({'a': 'j1', 'b': 'j3', 'z': 'j17', 'l': 'j7', 'r': 'j0', 'start': 'j6'}, _HAT), stick='hat'),
    }
    return D

DEFAULTS = _defaults()
SECTIONS = ['console', 'ps4', 'pad']
STICK_CHOICES = {'pad': [('left', "Left stick"), ('right', "Right stick"), ('none', "None")],
                 'ps4': [('left', "Left stick"), ('right', "Right stick"), ('none', "None")],
                 'console': [('hat', "The stick"), ('none', "None")]}

def default_sections(game):
    """{section: {action: [sources], 'stick': x}} for the game's built-in layout"""
    out = {}
    for sec, d in DEFAULTS[game].items():
        acts = GAME_ACTIONS[game][0]
        out[sec] = {a: (d[a].split() if a in d else []) for a in acts}
        out[sec]['stick'] = d.get('stick', 'left')
    return out

def effective(game, saved):
    """the sections for a game: the player's changes (saved: the settings' {section: {...}}) over the defaults"""
    d = default_sections(game)
    for sec, vals in (saved or {}).items():
        if sec not in d or not isinstance(vals, dict): continue
        for k, v in vals.items():
            if k == 'stick' and isinstance(v, str): d[sec]['stick'] = v
            elif k in d[sec] and isinstance(v, list): d[sec][k] = [str(x) for x in v]
        if game == 'bk' and 'trot' not in vals:       # saved before L1 and R1 were the two moves: they leave their old places
            for a, old in (('trot', 'cl'), ('barge', 'r')):
                d[sec][old] = [t for t in d[sec][old] if t not in d[sec][a]] or default_sections(game)[sec][old]
    return d

def is_custom(game, saved):
    return effective(game, saved) != default_sections(game)

def buttons_text(game, sections):
    """buttons.txt for a game"""
    acts = GAME_ACTIONS[game][0]
    head = ["# buttons.txt: which pad button is each game button (made by the AGSP Game Tool).",
            "# Edit by hand if you like: see the README. Delete this file to get the game's built-in layout back.", ""]
    titles = {'console': "the console's own pad", 'ps4': "a PlayStation 4 / 5 pad (buttons by number)", 'pad': "Xbox, Switch Pro and other standard pads"}
    lines = []
    for sec in ('pad', 'ps4', 'console'):
        s = sections[sec]
        lines.append("[%s]   # %s" % (sec, titles[sec]))
        lines.append("stick = %s" % s.get('stick', 'left'))
        if game == 'doom64' and sec != 'console': lines.append("stick2 = right")
        if game in ('ssb', 'remix'): lines.append("stick2 = %s" % ('none' if sec == 'console' else 'right'))     # the right stick smashes
        if game == 'sm64': lines.append("stick2 = %s" % ('none' if sec == 'console' else 'right'))      # what turns the Puppycam camera
        for a in (DOOM_ORDER if game == 'doom64' else ACTIONS):
            if a not in acts: continue
            lines.append("%-5s = %s" % (a, " ".join(s.get(a, [])) or "none"))
        lines.append("")
    return "\n".join(head + lines)


# ---- a layout as plain text (the README's tables and the Controls tab's "Show as text")
_SEC_PAD = {'console': 'console', 'ps4': 'ps', 'pad': 'xbox'}
_SEC_TITLE = {'console': "The console's own pad", 'ps4': "PlayStation 4 / 5 pad", 'pad': "Xbox, Switch Pro and other standard pads"}
_STICK_WORDS = {'left': "left stick", 'right': "right stick", 'hat': "the stick", 'none': "nothing"}

def layout_text(game, sections, secs=('pad', 'ps4', 'console'), title=None):
    """the layout of one game, for each kind of pad, in words: one line per game button, then the pad buttons on it"""
    acts, hints = GAME_ACTIONS[game]
    lines = [title] if title else []
    for sec in secs:
        s = sections[sec]; pad = _SEC_PAD[sec]
        lines.append("  %s" % _SEC_TITLE[sec])
        lines.append("    %-18s %s" % ("moves (N64 stick)", _STICK_WORDS.get(s.get('stick', 'left'), s.get('stick'))))
        for a in (DOOM_ORDER if game == 'doom64' else ACTIONS):
            if a not in acts: continue
            srcs = " or ".join(token_label(pad, t) for t in s.get(a, [])) or "(nothing)"
            h = "  [%s]" % hints[a] if a in hints else ""
            lines.append("    %-18s %s%s" % (label(game, a), srcs, h))
        lines.append("")
    return "\n".join(lines)
