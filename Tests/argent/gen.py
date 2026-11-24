#!/usr/bin/env python3
# Generates the YAML ports. Run: python3 Tests/argent/gen.py
import pathlib
root = pathlib.Path(__file__).parent
IPAD = ['-SillLayout', '834x1194']
PHONE = ['-SillLayout', '402x874', '-SillIdiom', 'phone']

def launch(args):
    a = ', '.join(f"'{x}'" for x in args)
    return f"  - launch: {{ ios: {{ app: com.uxheavy.sill, args: [{a}] }} }}\n"

def vis(sel, cond='visible', timeout=None):
    t = f", timeoutMs: {timeout}" if timeout else ''
    return f"  - tool: await-ui-element\n    args: {{ condition: {cond}, selector: {{ {sel} }}{t} }}\n"

def tap(x, y, note):
    return f"  - echo: 'tap {note}'\n  - tool: gesture-tap\n    args: {{ x: {x}, y: {y} }}\n  - await: {{ idle: true }}\n"

def swipe(fx, fy, tx, ty, dur, mom=False):
    return f"  - tool: gesture-swipe\n    args: {{ fromX: {fx}, fromY: {fy}, toX: {tx}, toY: {ty}, durationMs: {dur}, momentum: {str(mom).lower()} }}\n  - wait: 800\n  - await: {{ idle: true }}\n"

shot = "  - tool: screenshot\n"
def t(text): return f"text: '{text}'"
def i(ident): return f"identifier: '{ident}'"

def write(path, name, body):
    (root / path).write_text(f"version: 1\nrequires: {{ platform: ios }}\nsteps:\n{body}")

# iPad ids (id, else text)
APPS = i('square.grid.2x2'); TEXT = t('Text size'); KEYB = i('keyboard'); TRACK = i('rectangle.and.hand.point.up.left')
CTRL = i('slider.horizontal.3'); MIN = i('arrow.down.right.and.arrow.up.left')

write('ipad/smoke.yaml', 'smoke', launch(IPAD) + ''.join(vis(s) for s in [APPS, TEXT, KEYB, TRACK, CTRL, MIN]) + shot)

write('ipad/connect-screen.yaml', 'connect-screen',
    launch(IPAD + ['-SillConnectCase', 'methods'])
    + vis(t('Add a Mac')) + vis(t('Reconnect automatically')) + shot
    + tap(0.9615, 0.033, 'Add a Mac (toolbar plus)')
    + vis(t('Cancel')) + shot
    + tap(0.216, 0.254, 'first Cancel (the sheet toolbar one, first in reading order)')
    + vis(t('Reconnect automatically')))

write('ipad/pad-pencilkit-chrome.yaml', 'pad',
    launch(IPAD) + vis(APPS) + vis(MIN) + shot
    + tap(0.5245, 0.962, 'Text size') + vis(t('Off'))
    + tap(0.5245, 0.919, '1 times') + tap(0.5245, 0.962, 'Text size')
    + "  - echo: 'dock drag: Minimize controls to the trailing edge, 500 ms, no fling'\n"
    + swipe(0.7165, 0.962, 0.983, 0.5025, 500)
    + vis(APPS)
    + tap(0.9565, 0.526, 'Text size (trailing rail)') + vis(t('Off')) + shot
    + tap(0.9565, 0.526, 'Text size (close)')
    + tap(0.9565, 0.658, 'Minimize controls') + vis(APPS, 'hidden') + shot
    + tap(0.957, 0.962, 'Controls (corner orb)') + vis(APPS)
    + tap(0.9565, 0.592, 'Trackpad') + vis(t('Move the trackpad')) + shot
    + tap(0.882, 0.656, 'Close the trackpad') + vis(t('Move the trackpad'), 'hidden'))

write('ipad/switcher-and-controls.yaml', 'switcher',
    launch(IPAD)
    + tap(0.4285, 0.962, 'Apps') + vis(t('Done')) + vis(t('Windows')) + shot
    + tap(0.5, 0.607, 'Show the full Mac desktop (Desktop card; coordinates from -SillDrawer 1, unreachable after the hang)')
    + vis(CTRL) + shot
    + tap(0.6685, 0.962, 'Controls') + vis(t('Streaming')) + vis(t('This iPad')) + shot
    + swipe(0.5, 0.95, 0.5, 0.55, 400) + swipe(0.5, 0.95, 0.5, 0.55, 400)
    + vis(t('Disconnect from Mac mini')) + shot)

# iPhone ids
PA = t('Apps'); PK = i('keyboard'); PT = i('rectangle.and.hand.point.up.left'); PC = i('slider.horizontal.3'); PM = i('arrow.down.right.and.arrow.up.left')
write('phone/phone-workspace.yaml', 'phone',
    launch(PHONE) + ''.join(vis(s) for s in [PA, PK, PT, PC, PM]) + shot
    + tap(0.727, 0.9565, 'Minimize controls') + vis(PA, 'hidden')
    + tap(0.957, 0.962, 'Controls (corner orb)') + vis(PA)
    + tap(0.528, 0.9565, 'Trackpad') + vis(t('Stow trackpad')) + shot
    + tap(0.9195, 0.6035, 'Stow trackpad') + vis(PM)
    + tap(0.628, 0.9565, 'Controls') + vis(t('Full Screen')) + shot
    + tap(0.722, 0.743, 'Menus (first match: the button)') + vis(t('File')) + shot
    + tap(0.8535, 0.517, 'Done') + vis(PA))

write('phone/control-center.yaml', 'cc',
    launch(PHONE + ['-SillSettings', '1', '-SillSettingsCase', 'auto'])
    + vis(t('Streaming'), timeout=10000)
    + swipe(0.5, 0.93, 0.5, 0.55, 400)
    + vis("role: AXButton, text: 'Quality, Auto'") + shot)
