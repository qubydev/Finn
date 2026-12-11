"""
Shot list for part 1 (the user's first chunk, lines 0-113) -> shots.json.  python3 projects/crush_roommate/part1/shots.py
Times are on the voice-over timeline (audio/timeline.json). Apartment layout: see src/sets/apartment.py
"""
import json, os
D = os.path.dirname(os.path.abspath(__file__))

# ---- timing helpers: shots are tied to SCRIPT LINES / WORDS, not seconds, so they follow any new voice-over
TL = json.load(open(os.path.join(os.path.dirname(D), 'audio', 'timeline.json')))
def C(i):
    """cut point just before line i (middle of the pause before it); C(len) = end of audio"""
    if i <= 0: return 0.0
    if i >= len(TL): return TL[-1]['end'] + 0.6
    return round((TL[i - 1]['end'] + TL[i]['start']) / 2, 3)
def W(i, k):
    """just before word k of line i"""
    return round(TL[i]['words'][k][1] - 0.04, 3)
def END(i):
    return TL[i]['end']

R0 = [2.0, 2.05, 0.0]      # Rosie, leaning back against the kitchen island, barefoot in Finn's hoodie
F0 = [3.4, 0.95, 0.0]      # Finn, just out of the bedroom hallway
ROSIE = dict(id='rosie', model='girl_lead', pos=R0, rz=22, props={'outfit': 1, 'barefoot': 1})
FINN = dict(id='finn', model='blonde_boy', pos=F0, rz=-128, props={'outfit': 1, 'pajamas': 1})
RH = [2.0, 2.05, 1.30]     # Rosie head height (approx)
FH = [3.4, 0.95, 1.30]

def ch(base, **kw):
    d = dict(base); d.update(kw); return d

S = []
TRACE = []          # [source line, empty?] per shot() call (src/tools/retime_shots.py uses it)
def shot(name, t0, t1, cam, chars=(), set='apartment', light='day', **kw):
    import inspect
    line = next((f.lineno for f in inspect.stack() if f.function == '<module>' and f.filename.endswith('shots.py')), 0)
    empty = t1 - t0 < 0.05            # all its lines were cut from the script
    TRACE.append([line, empty])
    if empty:
        return
    s = dict(name=name, set=set, light=light, t0=t0, t1=t1, cam=cam, chars=list(chars)); s.update(kw); S.append(s)

# 0:00  "There's a girl standing in your kitchen,"
HB = {'R': 'PROP_Spoon', 'L': 'K_CerealBowl'}
shot('s001', C(0), W(0, 7), dict(pos=[4.9, 0.35, 1.65], target=[1.9, 2.5, 1.0], lens=24, fstop=4.0, focus='rosie', motion=['truck_l', 'push'], amt=1.2),
     [ch(ROSIE, pose='eat', expr='neutral', look=[1.9, 1.2, 1.0], hold=HB,
         keys=[[0.8, {'pose': 'bowl'}], [1.5, {'pose': 'eat'}]])])
#       "wearing your hoodie,"
shot('s002', W(0, 7), W(0, 10), dict(on='rosie', frame='MS', az=-15, el=-4, lens=40, fstop=2.2, focus='rosie', motion='crane_up'),
     [ch(ROSIE, pose='bowl', expr='neutral', look=[1.9, 1.0, 1.1], hold=HB)])
#       "eating your cereal,"
shot('s003', W(0, 10), W(0, 13), dict(on='rosie', frame='MCU', az=18, lens=50, fstop=1.8, focus='rosie', shift=0.08, push=0.04),
     [ch(ROSIE, pose='eat', expr='cat', look=[1.75, 1.1, 1.2], hold=HB, keys=[[0.45, {'pose': 'bowl', 'expr': 'happy'}]])])
#       "and looking at you like she's been living here for years."
shot('s004', W(0, 13), C(1), dict(on='rosie', frame='MCU', az=0, lens=40, fstop=2.0, focus='rosie', motion=['push', 'orbit_r']),
     [ch(ROSIE, pose='bowl', expr='neutral', look='cam', hold=HB, keys=[[1.0, {'expr': 'smirk'}]])])
# "Not just any girl. Rosie Hart."
shot('s005', C(1), C(3), dict(on='rosie', frame='CU', az=-10, lens=55, fstop=1.6, focus='rosie', motion=['push', 'truck_r']),
     [ch(ROSIE, pose='bowl', expr='smile', look='cam', hold=HB, keys=[[1.0, {'expr': 'wink'}], [1.6, {'expr': 'smile'}]])], dust=60)
# "The girl you've had a crush on since your first year of college."
shot('s006', C(3), C(4), dict(on='finn', frame='MCU', az=20, lens=45, fstop=2.0, focus='finn', motion=['push', 'orbit_l']),
     [ch(FINN, pose='idle', expr='dreamy', look='rosie', keys=[[1.6, {'expr': 'shy'}]]),     # user: no heart eyes, a shy look
      ch(ROSIE, pose='bowl', expr='smile', look='finn', hold=HB)])
# flashback: "The girl who once smiled at you in the hallway,"
shot('s007', C(4), W(4, 10), dict(on='rosie', frame='MS', az=12, lens=38, fstop=2.0, focus='rosie', push=0.05),
     [dict(id='rosie', model='girl_lead', pos=[-0.3, 2.35, 0.0], rz=-25, pose='relaxed', expr='neutral', look='cam',
           keys=[[0.7, {'expr': 'smile'}], [1.3, {'pose': 'small_wave', 'expr': 'happy'}]])],
     set='school', light='day', dust=80)
#       "and you spent the next three days wondering if it meant something."
shot('s008', W(4, 10), C(5), dict(pos=[8.55, 3.30, 2.30], target=[8.95, 3.75, 0.80], lens=28, fstop=2.8, focus='finn', move=[0, 0, -0.10]),
     [dict(id='finn', model='blonde_boy', pos=[8.95, 2.62, 0.76], rz=0, rx=-90, props={'outfit': 1, 'pajamas': 1},
           pose='idle', expr='thinking', look=None, keys=[[1.3, {'expr': 'dreamy'}], [2.4, {'expr': 'flustered'}]])], light='night')
# "And now she's standing barefoot in your kitchen."
shot('s009', C(5), C(6), dict(pos=[2.70, 0.28, 0.22], target=[2.0, 2.05, 0.72], lens=24, fstop=2.8, focus='rosie', motion='crane_up', amt=2.5),
     [ch(ROSIE, pose='bowl', expr='neutral', look=[2.3, 0.6, 0.8], hold=HB)])
# Rosie: "Morning, roomie."
shot('s010', C(6), C(7), dict(on='rosie', frame='MCU', az=-22, lens=45, fstop=2.0, focus='rosie', push=0.04),
     [ch(ROSIE, pose='bowl', expr='smile', look='finn', speaks='R', hold=HB,
         keys=[[0.25, {'expr': 'happy'}]]),
      ch(FINN, pose='idle', expr='stunned', look='rosie')])
# "You look at her."
shot('s011', C(7), C(8), dict(on='finn', frame='MCU', az=15, lens=50, fstop=1.8, focus='finn', motion='static', punch=[0.15, 1.3]),
     [ch(FINN, pose='idle', expr='shock', look='rosie'), ch(ROSIE, pose='bowl', expr='smile', look='finn', hold=HB)])
# "You look at your front door."
shot('s012', C(8), C(9), dict(pos=[2.1, 1.75, 1.45], target=[1.0, 0.0, 1.05], lens=35, fstop=2.8, push=0.10),
     [ch(FINN, pose='idle', expr='stunned', look=[1.0, 0.0, 1.1])])
# "You look back at her."
shot('s013', C(9), C(10), dict(on='finn', frame='CU', az=12, lens=50, fstop=1.8, focus='finn'),
     [ch(FINN, pose='idle', expr='stunned', look=[1.0, 0.0, 1.1], keys=[[0.35, {'look': 'rosie', 'expr': 'blank'}]]),
      ch(ROSIE, pose='bowl', expr='smile', look='finn', hold=HB)])
# Finn: "Am I dead?"
shot('s014', C(10), C(11), dict(on='finn', frame='CU', az=38, lens=55, fstop=1.6, focus='finn', motion='static', punch=[0.05, 1.22]),
     [ch(FINN, pose='idle', expr='blank', look='rosie', speaks='F'), ch(ROSIE, pose='bowl', expr='smile', look='finn', hold=HB)])
# Rosie: "Probably not. Your milk is, though."   (over Finn's shoulder)
shot('s015', C(11), W(11, 6), dict(on='rosie', frame='MCU', az=-30, lens=40, fstop=2.0, focus='rosie', motion='truck_r'),
     [ch(ROSIE, pose='hold_carton', expr='smirk', look='finn', speaks='R', hold={'R': 'K_Milk'}, keys=[[1.2, {'expr': 'unimpressed'}]]),
      ch(FINN, pose='idle', expr='deadpan', look='rosie')])
#        "It expired four days ago."
shot('s016', W(11, 6), C(12), dict(on='rosie', frame='MS', az=6, lens=45, fstop=1.8, focus='rosie', motion='push', punch=[0.35, 1.18]),
     [ch(ROSIE, pose='present_carton', expr='disgust', look='cam', speaks='R', hold={'R': 'K_Milk'})])


# =====================================================================================================
# helpers for the rest of the part
import math
def face(a, b):
    """rz so a character standing at a faces point b"""
    return round(math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1]))), 1)
def rel(t, base):
    return round(t - base, 3)
FINN_DAY = dict(id='finn', model='blonde_boy', props={'outfit': 1, 'pajamas': 1})
FINN_OUT = dict(id='finn', model='blonde_boy', props={'outfit': 0})                 # normal clothes (hoodie)
ROS = dict(id='rosie', model='girl_lead', props={'outfit': 1, 'barefoot': 1})
LEO = dict(id='leo', model='leo', props={})
def mk(base, **kw):
    d = dict(base); d.update(kw); return d
TV = [5.3, 4.72, 1.0]

# ---- "Okay, let's go back a little."  (freeze + pull out)
shot('s017', C(12), C(13), dict(pos=[4.35, 2.75, 1.5], target=[2.65, 1.45, 1.1], lens=30, fstop=3.2, motion='pull', amt=3.5, roll=-4),
     [ch(ROSIE, pose='bowl', expr='smile', look='finn', hold=HB), ch(FINN, pose='idle', expr='blank', look='rosie')])
# [SFX: rewind]  everything so far plays backwards fast in black & white (edit.py effect, nothing to render), then fade in
shot('srw', C(13), C(14), {}, [], fx='rewind', rewind=[0.0, C(13)])

# ---- intro montage (day, Finn in his normal clothes)
SC = [5.3, 3.35, 0]
shot('s018', C(14), W(14, 5), dict(on='finn', frame='MS', az=8, el=-6, lens=35, fstop=2.0, focus='finn', motion=['push', 'truck_r']),
     [mk(FINN_OUT, pos=SC, rz=0, pose='idle', expr='smile', look='cam', keys=[[0.35, {'pose': 'small_wave', 'expr': 'happy'}]])], dust=50, fade_in=0.6)
shot('s019', W(14, 5), W(14, 8), dict(on='finn', frame='MCU', az=-25, lens=40, fstop=1.8, focus='finn', motion=['orbit_l', 'push']),
     [mk(FINN_OUT, pos=[9.95, 1.15, 0], rz=8, pose='think', expr='thinking', look=[10.0, 0.35, 0.8], keys=[[0.6, {'expr': 'sleepy'}]])],
     hide=['B_DeskChair'])
shot('s020', W(14, 8), C(15), dict(pos=[0.45, 4.55, 2.35], target=[5.0, 1.4, 0.55], lens=18, fstop=5.6, motion='truck_r', amt=1.4),
     [mk(FINN_OUT, mark='Liv_Sofa_R', legs='sit', pose='relaxed', expr='neutral', look=TV)], dust=70)
shot('s021', C(15), C(16), dict(on='finn', frame='MS', az=12, lens=35, fstop=2.0, focus='finn', motion='push'),
     [mk(FINN_OUT, mark='Liv_Sofa_R', legs='sit', pose='relaxed', expr='neutral', look='cam', keys=[[0.4, {'pose': 'shrug', 'expr': 'deadpan'}]])])
# "College,"
shot('s022', C(16), W(16, 1), dict(on='finn', frame='MCU', az=-40, lens=45, fstop=1.8, focus='finn', motion='truck_l'),
     [mk(FINN_OUT, pos=[9.95, 1.15, 0], rz=8, pose='gamepad', expr='sleepy', look=[10.0, 0.3, 0.75])], hide=['B_DeskChair'])
# "video games,"
# night, his room: at the desk in front of the gaming PC, headphones on, lit by the screen
PCDESK = dict(set_rot={'B_DeskChair': 0}, items=[{'prop': 'PROP_GamingPC', 'pos': [10.2, 0.36, 0.76], 'rz': 180}],
              hide=['B_Laptop', 'B_Sketchbook', 'B_Markers', 'B_PencilCase', 'B_Stationery'] + ['B_Page%d' % k for k in range(5)])
shot('s023', W(16, 1), W(16, 3), dict(pos=[11.0, 1.35, 1.25], target=[10.1, 0.55, 0.95], lens=24, fstop=2.2, focus='finn', motion='push', amt=1.2),   # over the shoulder: the glowing game
     [mk(FINN_OUT, pos=[10.2, 0.97, 0.44], rz=0, legs='sit', pose='gamepad', expr='grit', look=[10.2, 0.3, 1.18], hold={'R': 'PROP_Gamepad'},
         wear=['PROP_Acc_Headphones'], keys=[[0.7, {'expr': 'happy'}]])], light='night', **PCDESK)
# "drawing comics,"
shot('s024', W(16, 3), W(16, 5), dict(pos=[10.45, 0.42, 1.0], target=[9.97, 1.15, 1.3], lens=28, fstop=2.0, focus='finn', motion='push'),
     [mk(FINN_OUT, pos=[9.95, 1.15, 0], rz=8, pose='eat', expr='happy', look=[10.05, 0.45, 0.76], hold={'R': 'PROP_Pen'})],
     hide=['B_DeskChair', 'B_Sketchbook'], items=[{'prop': 'PROP_Sketchbook_Open', 'pos': [10.0, 0.52, 0.765], 'rz': 175}])
# "and occasionally remembering to eat something that isn't instant noodles."
shot('s025', W(16, 5), C(17), dict(on='finn', frame='MS', az=-15, lens=35, fstop=2.0, focus='finn', motion=['truck_l', 'push']),
     [mk(FINN_OUT, mark='Kit_Island_Front', pose='eat', expr='deadpan', look=[1.75, 1.6, 1.0], hold={'R': 'PROP_Spoon', 'L': 'K_CerealBowl'},
         keys=[[rel(W(16, 12), W(16, 5)), {'expr': 'sad', 'pose': 'bowl'}]])])

# ---- last night: Leo's call (living room at night, TV glow)
LT = mk(FINN_OUT, mark='Liv_Sofa_L', legs='sit', pose='gamepad', look=TV, hold={'R': 'PROP_Gamepad'})
PHONE_SOFA = {'prop': 'PROP_Phone_Call', 'pos': [5.32, 1.3, 0.512], 'rz': 180}   # lying on the seat cushion (raycast top 0.510; was 0.58 = floating)
shot('s026', C(17), W(17, 2), dict(pos=[5.55, 0.3, 1.95], target=[5.1, 4.6, 0.85], lens=24, fstop=2.8, focus='finn', motion='push', amt=1.5),
     [mk(LT, expr='neutral')], light='night', items=[PHONE_SOFA], dust=30)
shot('s027', W(17, 2), C(18), dict(pos=[5.33, 1.72, 0.952], target=[5.32, 1.3, 0.512], lens=40, fstop=2.0, motion='push', amt=1.6),
     [mk(LT, expr='neutral')], light='night', items=[dict(PHONE_SOFA, buzz=[0.0, 3.0])])
# Leo at his place: tight shots, background melted to bokeh
LEO_P = [9.1, 2.0, 0]
LEOC = mk(LEO, pos=LEO_P, rz=-12, pose='phone_ear', hold={'R': 'PROP_Phone'}, speaks='L')
shot('s028', C(18), W(18, 5), dict(on='leo', frame='MCU', az=18, lens=50, fstop=1.4, focus='leo', motion=['push', 'truck_r']),
     [mk(LEOC, expr='happy', look='cam', keys=[[0.9, {'expr': 'smile'}]])], light='night')
shot('s029', W(18, 5), C(19), dict(on='finn', frame='MCU', az=-20, lens=45, fstop=1.8, focus='finn', motion='orbit_r'),
     [mk(LT, expr='neutral', keys=[[1.2, {'expr': 'deadpan'}]])], light='night', items=[PHONE_SOFA])
shot('s033', C(19), C(20), dict(on='finn', frame='CU', az=15, lens=55, fstop=1.6, focus='finn', motion='push'),
     [mk(LT, expr='deadpan', speaks='F')], light='night')
shot('s034', C(20), C(21), dict(on='leo', frame='CU', az=22, lens=55, fstop=1.4, focus='leo', motion='orbit_l'),
     [mk(LEOC, expr='smirk', look='cam', keys=[[1.6, {'expr': 'bigsmile'}]])], light='night')
shot('s035', C(21), C(22), dict(on='finn', frame='MCU', az=-25, lens=45, fstop=1.8, focus='finn', motion='truck_r'),
     [mk(LT, expr='annoyed', speaks='F')], light='night', items=[PHONE_SOFA])
shot('s036', C(22), C(23), dict(on='leo', frame='CU', az=0, lens=55, fstop=1.4, focus='leo', motion='push', punch=[rel(W(22, 5), C(22)), 1.15]),
     [mk(LEOC, expr='smile', look='cam', keys=[[rel(W(22, 3), C(22)), {'expr': 'tease'}]])], light='night')
shot('s040', C(23), C(24), dict(on='finn', frame='MS', az=-12, lens=35, fstop=2.0, focus='finn', motion='truck_l'),
     [mk(LT, expr='deadpan', speaks='F', keys=[[1.2, {'expr': 'smile'}]])], light='night', items=[PHONE_SOFA])
shot('s041', C(24), C(25), dict(on='leo', frame='CU', az=-20, el=-8, lens=50, fstop=1.4, focus='leo', motion='push', amt=1.8, roll=7),
     [mk(LEOC, speaks=None, expr='smirk', look='cam', keys=[[0.6, {'expr': 'tease'}]])], light='night')

# ---- the counter (morning): Rosie on the counter, swinging her legs, Finn's mug
RC = mk(ROS, mark='Kit_CounterSit', legs='sit_swing', pose='hold_cup', hold={'R': 'K_FinnMug'})
FC_P = [1.75, 3.72, 0]
FC = mk(FINN_DAY, pos=FC_P, rz=face(FC_P, [1.25, 4.6]), pose='idle')
shot('s042', C(25), W(25, 14), dict(on='rosie', frame='MS', az=-28, el=-10, lens=32, fstop=2.2, focus='rosie', motion=['crane_up', 'push']),
     [mk(RC, expr='neutral', look=[1.0, 3.2, 1.2], keys=[[1.2, {'pose': 'sip', 'expr': 'closed'}], [2.2, {'pose': 'hold_cup', 'expr': 'smile', 'look': 'finn'}]]),
      mk(FC, expr='stunned', look='rosie')])
shot('s043', W(25, 14), W(25, 20), dict(on='finn', frame='MCU', az=-40, lens=40, fstop=1.8, focus='finn', motion='push'),
     [mk(FC, expr='stunned', look='rosie'), mk(RC, expr='smile', look='finn')])
shot('s044', W(25, 20), W(25, 23), dict(pos=[1.62, 3.45, 0.55], target=[1.25, 4.25, 0.68], lens=30, fstop=2.0, focus=None, motion='truck_r'),
     [mk(RC, expr='smile', look='finn')])
shot('s045', W(25, 23), C(26), dict(on='rosie', frame='CU', az=-15, lens=55, fstop=1.6, focus='rosie', motion='push'),
     [mk(RC, pose='sip', expr='closed', look='finn', keys=[[1.3, {'pose': 'hold_cup', 'expr': 'cat'}]]), mk(FC, expr='stunned', look='rosie')])
shot('s046', C(26), C(27), dict(on='rosie', frame='MCU', az=-35, lens=40, fstop=1.8, focus='rosie', motion='truck_l'),
     [mk(RC, expr='tease', look='finn', speaks='R'), mk(FC, expr='deadpan', look='rosie')])
shot('s047', C(27), C(28), dict(on='finn', frame='MCU', az=-30, lens=45, fstop=1.8, focus='finn', motion='push'),
     [mk(FC, expr='shy', look='rosie', speaks='F', keys=[[1.6, {'expr': 'blush'}]]), mk(RC, expr='smile', look='finn')])
shot('s048', C(28), C(29), dict(on='rosie', frame='CU', az=10, lens=55, fstop=1.6, focus='rosie', motion='push'),
     [mk(RC, expr='neutral', look='finn', keys=[[0.3, {'expr': 'smile'}]]), mk(FC, expr='annoyed', look='rosie')])
shot('s049', C(29), C(30), dict(on='rosie', frame='CU', az=-12, el=-5, lens=55, fstop=1.6, focus='rosie', motion='push', amt=1.5),
     [mk(RC, expr='tease', look='finn', speaks='R'), mk(FC, expr='nervous', look='rosie')])
shot('s050', C(30), C(31), dict(on='finn', frame='CU', az=20, lens=55, fstop=1.6, focus='finn', motion='static', punch=[0.05, 1.25]),
     [mk(FC, expr='shock', pose='hands_up', look='rosie', speaks='F'), mk(RC, expr='tease', look='finn')])
shot('s051', C(31), C(32), dict(on='finn', frame='MS', az=-60, lens=35, fstop=2.0, focus='finn', motion='truck_r'),
     [mk(FC, expr='flustered', pose='hands_up', look='rosie', keys=[[0.3, {'pose': 'facepalm'}]]), mk(RC, expr='smirk', look='finn')])
shot('s052', C(32), C(33), dict(on='rosie', frame='CU', az=5, lens=60, fstop=1.6, focus='rosie', motion='push', amt=1.4),
     [mk(RC, expr='neutral', look='finn', keys=[[0.35, {'expr': 'smirk'}]]), mk(FC, expr='flustered', look='rosie')])
shot('s053', C(33), C(34), dict(on='rosie', frame='MCU', az=-20, lens=45, fstop=1.8, focus='rosie', motion='orbit_r'),
     [mk(RC, expr='tease', look='finn', speaks='R', keys=[[1.0, {'pose': 'sip', 'expr': 'closed'}]]), mk(FC, expr='flustered', look='rosie')])
# phone: "Your phone buzzes."  "It's Leo."  "You're welcome, bro."
PT = {'prop': 'PROP_Phone_Text', 'pos': [1.55, 2.62, 0.9], 'rz': 180}
shot('s054', C(34), C(35), dict(pos=[1.56, 2.86, 1.16], target=[1.55, 2.62, 0.9], lens=40, fstop=2.0, motion='push', amt=1.5),
     [], items=[dict(PT, buzz=[0.0, 1.2])])
shot('s055', C(35), C(36), dict(on='finn', frame='MCU', az=15, lens=45, fstop=1.8, focus='finn', motion='push'),
     [mk(FC, pose='phone_look', expr='curious', look=[1.6, 3.1, 0.95], hold={'R': 'PROP_Phone'}, keys=[[0.5, {'expr': 'deadpan'}]])])
shot('s056', C(36), C(37), dict(pos=[1.553, 2.72, 1.08], target=[1.55, 2.625, 0.9], lens=50, fstop=2.0, motion='push', amt=1.2, roll=3),
     [], items=[PT])
shot('s057', C(37), C(38), dict(on='finn', frame='CU', az=-10, el=-6, lens=55, fstop=1.6, focus='finn', motion='static', punch=[0.25, 1.2], roll=-8),
     [mk(FC, pose='phone_look', expr='angry', look=[1.6, 3.1, 0.95], hold={'R': 'PROP_Phone'})])

# ---- the bedroom rush
RS_P = [2.8, 3.95, 0]
SUIT = {'prop': 'PROP_Suitcase_Purple', 'pos': [3.2, 4.15, 0], 'rz': 15}
shot('s058', C(38), W(38, 5), dict(on='rosie', frame='MS', az=-20, lens=32, fstop=2.2, focus='rosie', motion=['truck_l', 'push']),
     [mk(ROS, pos=RS_P, rz=face(RS_P, FC_P), pose='relaxed', expr='happy', look='finn'), mk(FC, expr='neutral', look='rosie')], items=[SUIT])
shot('s059', W(38, 5), C(39), dict(on='rosie', frame='MCU', az=15, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(ROS, pos=RS_P, rz=face(RS_P, FC_P), pose='relaxed', expr='curious', look=[3.5, 2.5, 1.4], keys=[[0.7, {'look': 'finn', 'expr': 'smile'}]]),
      mk(FC, expr='neutral', look='rosie')], items=[SUIT])
FP_P = [3.0, 3.6, 0]
shot('s060', C(39), W(39, 5), dict(on='finn', frame='MS', az=-35, lens=35, fstop=2.0, focus='finn', motion='truck_r'),
     [mk(FINN_DAY, pos=FP_P, rz=face(FP_P, [7.0, 1.05]), pose='idle', expr='smile', look=[7.0, 1.05, 1.3],
         keys=[[0.25, {'pose': 'point'}]])])
shot('s061', W(39, 5), C(40), dict(on='finn', frame='CU', az=-15, lens=55, fstop=1.6, focus='finn', motion='static',
                                     punch=[rel(W(39, 8), W(39, 5)), 1.25], roll=6),
     [mk(FINN_DAY, pos=FP_P, rz=face(FP_P, [7.0, 1.05]), pose='point', expr='smile', look='cam',
         keys=[[rel(W(39, 7), W(39, 5)), {'expr': 'shock', 'pose': 'idle'}]])])
shot('s062', C(40), C(41), dict(pos=[10.25, 0.95, 1.25], target=[10.32, 0.42, 0.77], lens=40, fstop=2.0, motion='push', amt=2.0, roll=-6),
     [], hide=['B_DeskChair'], dust=70)
shot('s063', C(41), W(41, 5), dict(pos=[8.7, 0.45, 1.35], target=[7.1, 1.15, 1.05], lens=26, fstop=2.8, focus='finn', motion='truck_l'),
     [mk(FINN_DAY, pos=[5.5, 0.95, 0], rz=face([5.5, 0.95], [7.5, 0.95]), pose='arms_forward', expr='shock',
         walk=[[0.0, 1.05, [7.5, 0.95, 0]]], walk_turn=90)], set_rot={'Door_Bed_Hinge': 75})   # door swung into the bedroom: a clear run through the doorway
shot('s064', W(41, 5), C(42), dict(on='rosie', frame='MS', az=10, lens=35, fstop=2.0, focus='rosie', motion='push'),
     [mk(ROS, pos=[5.3, 2.3, 0], rz=face([5.3, 2.3], [7.0, 1.05]), pose='relaxed', expr='surprised', look=[7.0, 1.05, 1.2])],
     items=[{'prop': 'PROP_Suitcase_Purple', 'pos': [5.0, 2.55, 0], 'rz': 30}])
# at the bedroom door: Finn inside blocking it, Rosie outside
DR_P = [6.0, 1.6, 0]; DF_P = [7.02, 1.02, 0]      # Finn IN the doorway (wall x 7.0-7.12), Rosie outside; door swung into the bedroom
RD = mk(ROS, pos=DR_P, rz=face(DR_P, DF_P), pose='relaxed')
FD = mk(FINN_DAY, pos=DF_P, rz=face(DF_P, DR_P), pose='hands_up')
SUIT_D = {'prop': 'PROP_Suitcase_Purple', 'pos': [5.3, 2.5, 0], 'rz': 60}
shot('s065', C(42), C(43), dict(on='rosie', frame='MCU', az=30, lens=40, fstop=1.8, focus='rosie', motion='truck_r'),
     [mk(RD, expr='surprised', look='finn', speaks='R', keys=[[0.8, {'expr': 'curious'}]]), mk(FD, expr='nervous', look='rosie')], items=[SUIT_D], set_rot={'Door_Bed_Hinge': 75})
shot('s066', C(43), W(43, 4), dict(on='finn', frame='MCU', az=20, lens=45, fstop=1.8, focus='finn', motion='push'),
     [mk(FD, expr='nervous', look='rosie', speaks='F'), mk(RD, expr='curious', look='finn')], items=[SUIT_D], set_rot={'Door_Bed_Hinge': 75})
shot('s067', W(43, 4), C(44), dict(on='finn', frame='CU', az=-15, lens=55, fstop=1.6, focus='finn', motion='truck_l'),
     [mk(FD, expr='flustered', look='rosie', speaks='F'), mk(RD, expr='curious', look='finn')], set_rot={'Door_Bed_Hinge': 75})
# R "Private stuff?"  F "Art!"  R "Private art?"  F "Normal art!"
shot('s068', C(44), C(45), dict(on='rosie', frame='MCU', az=25, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(RD, expr='curious', look='finn', speaks='R', keys=[[0.6, {'expr': 'smirk'}]]), mk(FD, expr='nervous', look='rosie')], items=[SUIT_D], set_rot={'Door_Bed_Hinge': 75})
shot('s069', C(45), C(46), dict(on='finn', frame='CU', az=15, lens=55, fstop=1.6, focus='finn', motion='static', punch=[0.05, 1.2]),
     [mk(FD, expr='shock', look='rosie', speaks='F'), mk(RD, expr='smirk', look='finn')], set_rot={'Door_Bed_Hinge': 75})
shot('s070', C(46), C(47), dict(on='rosie', frame='CU', az=-10, lens=55, fstop=1.6, focus='rosie', motion='push', amt=1.4),
     [mk(RD, expr='tease', look='finn', speaks='R', keys=[[0.7, {'expr': 'cat'}]]), mk(FD, expr='flustered', look='rosie')], set_rot={'Door_Bed_Hinge': 75})
shot('s071', C(47), C(48), dict(on='finn', frame='MCU', az=-25, lens=45, fstop=1.8, focus='finn', motion='truck_r', punch=[0.1, 1.15]),
     [mk(FD, expr='flustered', pose='hands_up', look='rosie', speaks='F'), mk(RD, expr='tease', look='finn')], items=[SUIT_D], set_rot={'Door_Bed_Hinge': 75})
shot('s072', C(48), C(49), dict(on='rosie', frame='MS', az=10, lens=35, fstop=2.0, focus='rosie', motion='truck_r'),
     [mk(RD, expr='laugh', look='finn', pose='hand_chest'), mk(FD, expr='flustered', look='rosie')], items=[SUIT_D], set_rot={'Door_Bed_Hinge': 75})
shot('s073', C(49), W(49, 2), dict(on='rosie', frame='MCU', az=-15, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(RD, expr='happy', look='finn', speaks='R', pose='hand_chest')], set_rot={'Door_Bed_Hinge': 75})
shot('s074', W(49, 2), C(50), dict(on='rosie', frame='MCU', az=-30, lens=40, fstop=1.8, focus='rosie', motion='truck_l'),
     [mk(RD, expr='tease', look='finn', speaks='R', keys=[[1.2, {'expr': 'wink'}]]), mk(FD, expr='flustered', look='rosie')], set_rot={'Door_Bed_Hinge': 75})
# grabbing the sketchbook
FK_P = [9.95, 1.05, 0]
# Rosie looks around, sits on the bed and bounces
RB_P = [8.55, 2.0, 0]
shot('s077', C(50), W(50, 6), dict(on='rosie', frame='MS', az=10, lens=32, fstop=2.0, focus='rosie', motion='orbit_l', amt=1.5),
     [mk(ROS, pos=RB_P, rz=-30, pose='hands_back', expr='curious', look=[7.4, 3.8, 1.6],
         keys=[[0.8, {'look': [10.8, 3.8, 1.5], 'expr': 'happy'}], [1.5, {'look': [9.3, 4.9, 1.0]}]])])
SE = [9.35, 3.15, 0.60]           # on the duvet (top 0.62), foot edge at y 2.9
b0 = W(50, 6)
shot('s078', W(50, 6), C(51), dict(pos=[8.15, 1.15, 1.25], target=[9.3, 2.85, 0.75], lens=28, fstop=2.4, focus='rosie', motion='truck_r'),
     [mk(ROS, pos=SE, rz=0, legs='sit', pose='hands_lap', expr='happy', look='cam',
         keys=[[rel(W(50, 11), b0), {'pos': [SE[0], SE[1], SE[2] + 0.09]}], [rel(W(50, 11), b0) + 0.2, {'pos': SE}],
               [rel(W(50, 12), b0), {'pos': [SE[0], SE[1], SE[2] + 0.09], 'expr': 'laugh'}], [rel(W(50, 12), b0) + 0.2, {'pos': SE}]])])
RBED = mk(ROS, pos=SE, rz=0, legs='sit', pose='hands_lap')
FB_P = [8.9, 1.55, 0]
FB = mk(FINN_DAY, pos=FB_P, rz=face(FB_P, SE), pose='hug_book', hold={'L': 'B_Sketchbook'})
shot('s079', C(51), C(52), dict(on='rosie', frame='MCU', az=-15, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(RBED, expr='happy', look='finn', speaks='R', keys=[[0.6, {'expr': 'cat'}]]), mk(FB, expr='nervous', look='rosie')])
shot('s080', C(52), C(53), dict(on='finn', frame='MS', az=-20, lens=35, fstop=2.0, focus='finn', motion='truck_l'),
     [mk(FB, expr='nervous', look='rosie', speaks='F', keys=[[1.5, {'expr': 'blush'}]]), mk(RBED, expr='smile', look='finn')])
shot('s081', C(53), C(54), dict(on='rosie', frame='CU', az=8, lens=55, fstop=1.6, focus='rosie', motion='push'),
     [mk(RBED, expr='neutral', look=[9.0, 2.3, 0.9], keys=[[0.25, {'look': 'finn'}]]), mk(FB, expr='blush', look='rosie')])
shot('s082', C(54), C(55), dict(on='rosie', frame='CU', az=-8, lens=55, fstop=1.6, focus='rosie', motion='static', punch=[0.1, 1.12]),
     [mk(RBED, expr='curious', look='finn', speaks='R'), mk(FB, expr='blush', look='rosie')])
shot('s083', C(55), C(56), dict(on='finn', frame='MCU', az=20, lens=45, fstop=1.8, focus='finn', motion='push'),
     [mk(FB, expr='nervous', look='rosie', speaks='F', keys=[[0.6, {'pose': 'shrug'}]]), mk(RBED, expr='curious', look='finn')])
shot('s084', C(56), C(57), dict(on='rosie', frame='MS', az=30, lens=35, fstop=2.0, focus='rosie', motion='truck_r'),
     [mk(RBED, expr='tease', look='finn', speaks='R', keys=[[0.5, {'pose': 'pat'}], [1.8, {'pose': 'hands_lap'}]]), mk(FB, expr='nervous', look='rosie')])
shot('s087', C(57), C(58), dict(on='rosie', frame='CU', az=-18, el=-8, lens=50, fstop=1.6, focus='rosie', motion='push', amt=1.4),
     [mk(RBED, expr='smirk', look='finn', speaks='R', keys=[[1.6, {'expr': 'tease'}]]), mk(FB, expr='blank', look='rosie')])
shot('s088', C(58), C(59), dict(on='finn', frame='CU', az=15, lens=55, fstop=1.6, focus='finn', motion='static', punch=[0.05, 1.22]),
     [mk(FB, expr='angry', look='rosie', speaks='F', keys=[[0.6, {'expr': 'flustered'}]]), mk(RBED, expr='tease', look='finn')])
shot('s089', C(59), C(60), dict(on='rosie', frame='MS', az=15, lens=35, fstop=2.0, focus='rosie', motion='push'),
     [mk(RBED, expr='happy', look='finn', speaks='R', keys=[[1.2, {'expr': 'curious'}]]), mk(FB, expr='flustered', look='rosie')])
shot('s090', C(60), C(61), dict(on='finn', frame='MCU', az=-20, lens=45, fstop=1.8, focus='finn', motion='truck_r'),
     [mk(FB, expr='nervous', look='rosie', speaks='F'), mk(RBED, expr='curious', look='finn')])
shot('s091', C(61), C(62), dict(on='rosie', frame='CU', az=12, lens=55, fstop=1.6, focus='rosie', motion='static', punch=[0.5, 1.15]),
     [mk(RBED, expr='smirk', look='finn', speaks='R', keys=[[0.7, {'expr': 'wink'}]]), mk(FB, expr='nervous', look='rosie')])
# she claims the left side
LY = 0.74
RL_P = [8.85, 3.3, LY]
shot('s093', C(62), C(63), dict(on='finn', frame='MCU', az=10, lens=45, fstop=1.8, focus='finn', motion='push', amt=1.3),
     [mk(FB, expr='blush', look=[8.9, 4.3, 0.8], keys=[[1.2, {'expr': 'dreamy'}]])])
shot('s094', C(63), C(64), dict(pos=[8.85, 3.75, 1.6], target=[8.85, 4.6, 0.8], lens=38, fstop=1.8, focus='rosie', motion='static',
                                  punch=[0.3, 1.25], roll=10),
     [mk(ROS, pos=RL_P, rz=0, rx=-90, pose='lie', expr='smirk', look='cam')])

# ---- that night in bed (Finn on the very edge)
NF_P = [8.62, 3.3, LY]; NR_P = [9.72, 3.3, LY]
NFIN = mk(FINN_DAY, pos=NF_P, rz=0, rx=-90, pose='lie_stiff', props={'outfit': 1, 'pajamas': 1, 'duck_print': 1})   # slept in the duck tee (part 2)
NROS = mk(ROS, pos=NR_P, rz=0, rx=-90, pose='lie')
TOP = dict(pos=[9.15, 3.2, 2.55], target=[9.15, 4.05, 0.6], lens=22, fstop=4.0)
shot('s095', C(64), W(64, 11), dict(TOP, motion='push', amt=1.2), [mk(NFIN, expr='stunned', look=None), mk(NROS, expr='closed', look=None)], light='night')
FHC = dict(pos=[8.66, 4.0, 1.9], target=[8.64, 4.6, 0.8], lens=35, fstop=1.8, focus='finn')
RHC = dict(pos=[9.7, 4.0, 1.9], target=[9.72, 4.6, 0.8], lens=35, fstop=1.8, focus='rosie')
shot('s096', W(64, 11), W(64, 16), dict(FHC, motion='push'), [mk(NFIN, expr='blank', look=None), mk(NROS, expr='closed', look=None)], light='night')
shot('s097', W(64, 16), C(65), dict(FHC, motion='push', amt=1.6), [mk(NFIN, expr='nervous', look=None, keys=[[1.0, {'expr': 'flustered'}]]),
                                                               mk(NROS, expr='closed', look=None)], light='night')
shot('s098', C(65), C(66), dict(RHC, motion='truck_l'), [mk(NROS, expr='closed', look=None), mk(NFIN, expr='blank', look=None)], light='night')
shot('s099', C(66), C(67), dict(RHC, motion='push'), [mk(NROS, expr='closed', look=None, speaks='R', keys=[[0.2, {'expr': 'neutral', 'look': 'finn'}]]),
                                                     mk(NFIN, expr='blank', look=None)], light='night')
shot('s100', C(67), C(68), dict(FHC, motion='static', punch=[0.05, 1.15]), [mk(NFIN, expr='shock', look=None, speaks='F'), mk(NROS, expr='neutral', look='finn')],
     light='night')
shot('s101', C(68), C(69), dict(pos=[9.15, 3.55, 1.6], target=[9.2, 4.6, 0.8], lens=32, fstop=2.2, focus='rosie', motion='push'),
     [mk(NROS, expr='curious', look='finn', speaks='R'), mk(NFIN, expr='nervous', look=None)], light='night')
shot('s102', C(69), C(70), dict(FHC, motion='truck_r'), [mk(NFIN, expr='nervous', look=None, speaks='F'), mk(NROS, expr='curious', look='finn')], light='night')
HALF = [8.38, 3.3, LY]
shot('s103', C(70), C(71), dict(pos=[9.0, 1.75, 1.15], target=[8.8, 3.9, 0.62], lens=26, fstop=2.8, focus='rosie', motion='push'),
     [mk(NFIN, pos=HALF, expr='nervous', look=None), mk(NROS, expr='deadpan', look='finn', speaks='R')], light='night')
shot('s104', C(71), C(72), dict(FHC, pos=[8.42, 4.0, 1.9], target=[8.4, 4.6, 0.8], motion='push'),
     [mk(NFIN, pos=HALF, expr='flustered', look=None, speaks='F'), mk(NROS, expr='deadpan', look='finn')], light='night')
shot('s105', C(72), W(72, 2), dict(RHC, motion='push'), [mk(NROS, expr='laugh', look='finn'), mk(NFIN, pos=HALF, expr='flustered', look=None)], light='night')
g0 = W(72, 2)
shot('s106', W(72, 2), C(73), dict(TOP, pos=[9.0, 3.25, 2.45], lens=24, motion='push', amt=1.4),
     [mk(NROS, expr='happy', look='finn', keys=[[0.2, {'pose': 'reach_side'}], [rel(W(72, 6), g0) + 0.4, {'pose': 'lie'}]]),
      mk(NFIN, pos=HALF, expr='flustered', look=None,
         keys=[[rel(W(72, 6), g0), {'pos': HALF}], [rel(W(72, 6), g0) + 0.45, {'pos': [8.78, 3.3, LY], 'expr': 'shock'}]])], light='night')
CL = [8.78, 3.3, LY]
shot('s107', C(73), C(74), dict(RHC, pos=[9.55, 4.0, 1.9], target=[9.6, 4.6, 0.8], motion='push'),
     [mk(NROS, expr='smile', look='finn', speaks='R', keys=[[1.0, {'expr': 'closed'}]]), mk(NFIN, pos=CL, expr='shock', look=None)], light='night')
shot('s109', C(74), C(75), dict(RHC, pos=[9.55, 4.0, 1.9], target=[9.6, 4.6, 0.8], motion='static', punch=[1.7, 1.18]),
     [mk(NROS, expr='closed', look=None, speaks='R', keys=[[0.3, {'expr': 'tease', 'look': 'finn'}]]), mk(NFIN, pos=CL, expr='smile', look=None)],
     light='night')
shot('s110', C(75), C(76), dict(TOP, pos=[9.0, 3.3, 2.5], target=[8.95, 4.1, 0.6], motion='push', amt=1.6),
     [mk(NFIN, pos=CL, expr='blank', look=None), mk(NROS, expr='closed', look=None)], light='night', dust=40)


_SHOT = shot
def nshot(t0, t1, cam, chars=(), **kw):
    """next shot number automatically (s111, s112, ...)"""
    _SHOT('s%03d' % (len(S) + 1), t0, t1, cam, chars, **kw)
    return t0
FINN_PJ = dict(id='finn', model='blonde_boy', props={'outfit': 1, 'pajamas': 1, 'duck_print': 1})   # slept in the duck tee
FINN_PL = dict(id='finn', model='blonde_boy', props={'outfit': 1, 'pajamas': 1, 'duck_print': 0})   # changed: plain tee
ROS_H = dict(id='rosie', model='girl_lead', props={'outfit': 1, 'barefoot': 1})                     # Finn's hoodie, barefoot

# =======================================================================================================
# THE MORNING AFTER (bed)  lines 82-93  (s111-)
# =======================================================================================================
LY = 0.74
BF = [8.78, 3.3, LY]; BR = [9.3, 3.1, LY]        # her head at his shoulder (heads ~0.41 wide: centres >= 0.45 apart)
BFIN = mk(FINN_PJ, pos=BF, rz=0, rx=-90, pose='lie_stiff')
BROS = mk(ROS_H, pos=BR, rz=0, rx=-90, pose='lie')     # arms at her sides (the user: keep it normal, no arm-wrap pose)
TOP = dict(pos=[8.95, 3.1, 2.55], target=[8.95, 4.1, 0.6], lens=24, fstop=4.0)
FHC = dict(pos=[8.82, 3.95, 1.95], target=[8.85, 4.6, 0.8], lens=30, fstop=1.8, focus='finn')
RHC = dict(pos=[9.12, 3.8, 1.95], target=[9.1, 4.45, 0.8], lens=30, fstop=1.8, focus='rosie')
TWO = dict(pos=[8.93, 3.75, 1.75], target=[8.93, 4.65, 0.78], lens=28, fstop=2.2, focus='finn')
HIP = 0.70                       # hip joint height of both rigs (thigh head)
def sit_up(feet, t0, t1, n=3):
    """keys: lying face up (rx -90, root = feet) -> sitting up in bed, legs straight out (sit_long), pivoting on the hips
    (the root alone would swing the whole body up like a plank). Hips stay at (x, y + HIP, z)."""
    x, y, z = feet; hy = y + HIP; step = (t1 - t0) / n; ks = []
    for i in range(1, n):
        a = math.radians(-90 * (1 - i / n))
        ks.append([t0 + i * step, {'rx': -90 * (1 - i / n), 'pos': [x, hy + HIP * math.sin(a), z - HIP * math.cos(a)], 'ease': round(step * 24)}])
    ks.append([t1, {'rx': 0, 'pos': [x, hy, z - 0.04], 'legs': 'sit_long', 'legs_ease': round((t1 - t0) * 24), 'ease': round(step * 24)}])
    return ks
# "The next morning, you open your eyes"
nshot(C(76), W(76, 7), dict(FHC, motion='push', amt=1.2), [mk(BFIN, expr='closed', look=None, keys=[[1.2, {'expr': 'sleepy'}]]), mk(BROS, expr='closed', look=None)], dust=60)
# "and discover something that nearly gives you a heart attack."
nshot(W(76, 7), C(77), dict(FHC, motion='static', punch=[1.3, 1.3]), [mk(BFIN, expr='sleepy', look=None, keys=[[1.2, {'expr': 'shock'}]]),
                                                                      mk(BROS, expr='closed', look=None)])
# "Rosie's head is resting on your shoulder,"
nshot(C(77), W(77, 7), dict(TWO, motion='push'), [mk(BFIN, expr='stunned', look=None), mk(BROS, expr='closed', look=None)], dust=50)
# "and her arm is wrapped around yours."
nshot(W(77, 7), C(78), dict(pos=[9.3, 3.75, 2.15], target=[8.95, 4.3, 0.75], lens=30, fstop=2.0, motion='truck_l', amt=1.5),
     [mk(BFIN, expr='stunned', look=None), mk(BROS, expr='smile', look=None, keys=[[0.1, {'expr': 'closed'}]])])
# "Then she slowly opens her eyes."
nshot(C(78), C(79), dict(RHC, motion='push', amt=1.3), [mk(BROS, expr='closed', look=None, keys=[[1.0, {'expr': 'sleepy'}]]),
                                                       mk(BFIN, expr='blank', look=None)])
# R "Morning."
nshot(C(79), C(80), dict(RHC, motion='push'), [mk(BROS, expr='sleepy', look='finn', speaks='R'), mk(BFIN, expr='blank', look=None)])
# F "Morning."
nshot(C(80), C(81), dict(FHC, motion='push'), [mk(BFIN, expr='nervous', look='rosie', speaks='F'), mk(BROS, expr='sleepy', look='finn')])
# "She looks at her arm, then at you."
nshot(C(81), C(82), dict(TWO, motion='push'), [mk(BROS, expr='curious', look=[8.85, 3.6, 0.85], keys=[[1.0, {'look': 'finn', 'expr': 'neutral'}]]),
                                              mk(BFIN, expr='nervous', look='rosie')])
# R "Huh. You're actually pretty comfortable."
nshot(C(82), C(83), dict(RHC, motion='truck_r'), [mk(BROS, expr='curious', look='finn', speaks='R', keys=[[1.4, {'expr': 'smile'}]]),
                                                 mk(BFIN, expr='nervous', look='rosie')])
# F "Thanks?"
nshot(C(83), C(84), dict(FHC, motion='static', punch=[0.1, 1.15]), [mk(BFIN, expr='flustered', look='rosie', speaks='F'), mk(BROS, expr='smile', look='finn')])
# R "Better than my pillow."
nshot(C(84), C(85), dict(RHC, motion='push'), [mk(BROS, expr='tease', look='finn', speaks='R', keys=[[1.4, {'expr': 'cat'}]]), mk(BFIN, expr='flustered', look='rosie')])
# "She gets out of bed and walks toward the kitchen like absolutely nothing happened."
b = C(85)
nshot(C(85), C(86), dict(pos=[7.7, 0.55, 1.65], target=[9.0, 2.6, 0.7], lens=22, fstop=4.0, motion='truck_r'),
     [mk(BFIN, expr='stunned', look=None),
      mk(ROS_H, pos=BR, rz=0, rx=-90, pose='lie', expr='happy', look=None,
         # sits up from the hips, scoots to the foot of the bed (legs drop over the edge), stands, walks out
         keys=sit_up(BR, 0.35, 1.0) + [[1.0, {'pose': 'idle'}],
               [1.6, {'pos': [9.3, 3.2, 0.62], 'ease': 12, 'legs': 'sit', 'legs_ease': 6}],
               [2.2, {'pos': [9.3, 2.68, 0], 'ease': 10, 'legs': 'stand', 'legs_ease': 10}]],
         walk=[[2.35, 3.8, [7.9, 1.05, 0]], [3.8, 5.0, [6.6, 1.05, 0]]])], hide=['Door_Bed_Hinge'])

# =======================================================================================================
# MUGS + DUCK TEE  lines 94-113
# =======================================================================================================
# "Five minutes later, you hear her calling."
nshot(C(86), C(87), dict(TOP, motion='push', amt=1.2), [mk(BFIN, pos=[8.95, 3.3, LY], expr='dreamy', look=None, pose='lie')], dust=60)
TS = [2.95, 4.25, 0]; BTS = [2.95, 3.70, 0]      # 0.55 apart: the big heads must not touch
RT = mk(ROS_H, pos=TS, rz=180, legs='tiptoe', pose='reach_up')
# R "Finn, emergency."
nshot(C(87), C(88), dict(on='rosie', frame='MS', az=150, el=-6, lens=35, fstop=2.0, focus='rosie', motion='push'),
     [mk(RT, expr='annoyed', look=[2.95, 2.5, 1.3], speaks='R')])
# "You jump out of bed."
nshot(C(88), C(89), dict(pos=[9.7, 0.9, 1.45], target=[8.9, 3.0, 1.0], lens=22, fstop=3.0, motion='static', punch=[0.8, 1.15]),   # high enough to keep him in frame standing on the bed
     [mk(BFIN, pos=[8.95, 3.3, LY], expr='shock', look=None, pose='lie',      # snaps up from the hips, springs off the mattress, lands at the foot
         keys=sit_up([8.95, 3.3, LY], 0.06, 0.30, n=2) + [[0.52, {'pos': [8.9, 3.1, 0.62], 'ease': 5, 'legs': 'stand', 'legs_ease': 5}],
               [0.78, {'pos': [8.7, 2.3, 0], 'rz': 20, 'ease': 6, 'pose': 'hands_up'}]])])
# F "What happened?"
nshot(C(89), C(90), dict(on='finn', frame='MS', az=-20, lens=32, fstop=2.2, focus='finn', motion='truck_l'),
     [mk(FINN_PJ, pos=[4.3, 1.9, 0], rz=face([4.3, 1.9], TS), pose='hands_up', expr='shock', look='rosie', speaks='F'),
      mk(RT, expr='annoyed', look='finn')])
# R "I can't reach the coffee mugs."
nshot(C(90), C(91), dict(on='rosie', frame='MCU', az=200, lens=40, fstop=1.8, focus='rosie', motion='push'),
     [mk(RT, expr='pout', look=[2.95, 4.9, 1.95], speaks='R', keys=[[0.9, {'look': [3.6, 2.6, 1.3]}]])])
# "You follow her into the kitchen, where she's standing on her tiptoes,"
nshot(C(91), W(91, 12), dict(pos=[1.55, 3.0, 1.15], target=[2.95, 4.5, 1.2], lens=26, fstop=2.5, focus='rosie', motion='truck_r'),
     [mk(RT, expr='grit', look=[2.95, 4.9, 1.95]), mk(FINN_PJ, pos=[4.4, 2.6, 0], rz=face([4.4, 2.6], TS), pose='idle', expr='curious', look='rosie',
                                                         walk=[[0.3, 2.2, [3.4, 3.5, 0]]])])
# "trying to reach the top shelf."  (feet on tiptoe, then the mugs)
nshot(W(91, 12), C(92), dict(pos=[2.75, 3.75, 0.25], target=[2.95, 4.3, 0.12], lens=35, fstop=2.0, motion='crane_up', amt=1.5),
     [mk(RT, expr='grit', look=[2.95, 4.9, 1.95])])
# "You reach over her and grab a mug."
nshot(C(92), C(93), dict(pos=[1.7, 3.35, 1.7], target=[2.95, 4.5, 1.65], lens=28, fstop=2.5, focus='rosie', motion='push'),
     [mk(RT, expr='grit', look=[2.95, 4.9, 1.95]),
      mk(FINN_PJ, pos=BTS, rz=180, pose='idle', expr='neutral', look=[2.95, 4.9, 1.95], keys=[[0.2, {'pose': 'reach_up'}], [1.2, {'pose': 'hold_cup'}]],
         hold={'R': 'K_TopMug2'})])
# "She turns around."
nshot(C(93), C(94), dict(pos=[3.7, 2.75, 1.5], target=[2.95, 4.25, 1.22], lens=38, fstop=1.8, focus='rosie', motion='push'),   # over Finn's shoulder: she turns to face him
     [mk(RT, legs='stand', pose='idle', expr='neutral', look=[2.95, 4.9, 1.95], keys=[[0.3, {'rz': 0, 'look': 'finn', 'expr': 'surprised'}]]),
      mk(FINN_PJ, pos=BTS, rz=180, pose='hold_cup', expr='neutral', look='rosie', hold={'R': 'K_TopMug2'})], hide=[])
RS0 = mk(ROS_H, pos=TS, rz=0, pose='idle')
FS0 = mk(FINN_PJ, pos=BTS, rz=180, pose='hold_cup', hold={'R': 'K_TopMug2'})
# "And suddenly, you realize how close you're standing."
nshot(C(94), C(95), dict(pos=[1.75, 3.98, 1.32], target=[2.95, 3.98, 1.3], lens=32, fstop=2.0, focus='finn', motion='push', amt=1.4),
     [mk(RS0, expr='surprised', look='finn'), mk(FS0, expr='stunned', look='rosie')], dust=70)
# "She's looking directly into your eyes,"
nshot(C(95), W(95, 6), dict(on='rosie', frame='CU', az=8, lens=55, fstop=1.6, focus='rosie', motion='push', amt=1.3),
     [mk(RS0, expr='neutral', look='finn', keys=[[1.0, {'expr': 'blush'}]]), mk(FS0, expr='stunned', look='rosie')])
# "and you're close enough to notice that she smells like strawberries."
nshot(W(95, 6), C(96), dict(pos=[3.75, 4.35, 1.38], target=[2.95, 3.72, 1.2], lens=35, fstop=1.6, focus='finn', motion='push', amt=1.2),   # past her shoulder (an auto CU sat inside her head)
     [mk(FS0, expr='stunned', look='rosie', keys=[[1.8, {'expr': 'dreamy'}]]), mk(RS0, expr='blush', look='finn')], dust=90)
# "Then she looks down at your shirt."
nshot(C(96), C(97), dict(on='rosie', frame='MCU', az=10, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(RS0, expr='blush', look='finn', keys=[[0.6, {'look': [2.95, 3.85, 1.0], 'expr': 'curious'}]]), mk(FS0, expr='dreamy', look='rosie')])
# R "Is that a cartoon duck?"  (insert: the duck)
nshot(C(97), W(97, 3), dict(pos=[2.95, 4.22, 0.95], target=[2.95, 3.7, 0.84], lens=26, fstop=2.0, motion='push', amt=1.5),
     [mk(FS0, expr='dreamy', look='rosie')])
nshot(W(97, 3), C(98), dict(on='rosie', frame='CU', az=-10, lens=55, fstop=1.6, focus='rosie', motion='static', punch=[0.2, 1.15]),
     [mk(RS0, expr='curious', look=[2.95, 3.85, 1.0], speaks='R', keys=[[0.5, {'expr': 'smirk', 'look': 'finn'}]])])   # her close-up only (Finn off-screen: his head sat right beside hers)
# "You step back."
nshot(C(98), C(99), dict(pos=[1.75, 3.6, 1.3], target=[2.95, 3.9, 1.2], lens=30, fstop=2.2, focus='finn', motion='truck_l'),
     [mk(RS0, expr='smirk', look='finn'), mk(FS0, expr='flustered', look='rosie', keys=[[0.15, {'pos': [2.95, 3.4, 0], 'ease': 6}]])])
FS1 = mk(FS0, pos=[2.95, 3.4, 0])
# F "It's limited edition."
nshot(C(99), C(100), dict(on='finn', frame='MCU', az=-25, lens=45, fstop=1.8, focus='finn', motion='push'),
     [mk(FS1, expr='flustered', look='rosie', speaks='F', keys=[[0.7, {'pose': 'hand_chest', 'expr': 'deadpan'}]]), mk(RS0, expr='smirk', look='finn')])
# R "Of course it is."
nshot(C(100), C(101), dict(on='rosie', frame='MCU', az=20, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(RS0, expr='tease', look='finn', speaks='R'), mk(FS1, expr='deadpan', look='rosie')])
# "She takes the mug, laughing."
nshot(C(101), C(102), dict(pos=[4.35, 3.85, 1.3], target=[2.95, 3.85, 1.12], lens=28, fstop=2.4, focus='rosie', motion='truck_r'),
     [mk(RS0, pose='idle', expr='laugh', look='finn', keys=[[0.4, {'pose': 'hold_cup'}]], hold={'R': 'K_TopMug2'}),
      mk(FS1, pose='hold_cup', expr='deadpan', look='rosie', hold={}, keys=[[0.4, {'pose': 'idle'}]])])
# "You go straight back to your bedroom and change your shirt."
nshot(C(102), W(102, 8), dict(pos=[6.5, 0.45, 1.55], target=[4.5, 2.0, 1.0], lens=24, fstop=3.5, motion='truck_r'),
     [mk(FS1, pos=[3.6, 2.9, 0], rz=-120, pose='idle', expr='deadpan', look=None, hold={}, walk=[[0.0, 2.0, [7.4, 1.05, 0]]])])
nshot(W(102, 8), C(103), dict(on='finn', frame='MS', az=10, lens=35, fstop=2.0, focus='finn', motion='static', punch=[0.55, 1.15]),
     [mk(FINN_PJ, pos=[8.0, 4.0, 0], rz=0, pose='idle', expr='deadpan', look='cam', keys=[[0.5, {'props': {'duck_print': 0}, 'expr': 'smirk'}]])])
# "It's only been one night."
nshot(C(103), C(104), dict(on='finn', frame='MS', az=-15, el=8, lens=32, fstop=2.2, focus='finn', motion='pull'),
     [mk(FINN_PL, pos=[9.35, 3.15, 0.60], rz=0, legs='sit', pose='hands_lap', expr='blank', look=None)])
# "You've got three more weeks of this."
nshot(C(104), C(105), dict(on='finn', frame='MCU', az=0, el=-5, lens=40, fstop=1.8, focus='finn', motion='push', amt=1.4),
     [mk(FINN_PL, pos=[9.35, 3.15, 0.60], rz=0, legs='sit', pose='facepalm', expr='annoyed', look=None)], dust=40)

# #######################################################################################################
# FROM HERE: lines 114-515 (college -> the dream). One part for the whole video (the user: "make the full").
# #######################################################################################################
shot = nshot
# ---- cast ---------------------------------------------------------------------------------------------
FINN_PJ = dict(id='finn', model='blonde_boy', props={'outfit': 1, 'pajamas': 1, 'duck_print': 1})   # slept in the duck tee
FINN_PL = dict(id='finn', model='blonde_boy', props={'outfit': 1, 'pajamas': 1, 'duck_print': 0})   # changed: plain tee
FINN = dict(id='finn', model='blonde_boy', props={'outfit': 0})                                     # teal hoodie (college / evening)
ROS_H = dict(id='rosie', model='girl_lead', props={'outfit': 1, 'barefoot': 1})                     # Finn's hoodie, barefoot
ROS = dict(id='rosie', model='girl_lead', props={'outfit': 0, 'barefoot': 0})                       # jacket + skirt
ROS_E = dict(id='rosie', model='girl_lead', props={'outfit': 0, 'barefoot': 1})                     # evening at home
LEO = dict(id='leo', model='leo', props={})
JACE = dict(id='jace', model='jace', props={})
KAI = dict(id='kai', model='student_kai', props={})
MAX = dict(id='max', model='student_max', props={})
MIA = dict(id='mia', model='student_mia', props={})


# =======================================================================================================
# COLLEGE: the café  lines 114-133   (set "college": Finn's table at (6.0, 2.7))
# =======================================================================================================
CF = [5.3, 3.32, 0.45]; CL = [5.3, 2.08, 0.45]; CK = [5.3, 4.23, 0.45]
FC = mk(FINN, pos=CF, rz=0, legs='sit', pose='hands_lap')
LC = mk(LEO, pos=CL, rz=180, legs='sit', pose='eat')
KC = mk(KAI, pos=CK, rz=180, legs='sit', pose='hands_lap', wear=['PROP_Acc_Headphones'])
MIA_BG = mk(MIA, pos=[9.0, 3.32, 0.45], rz=0, legs='sit', pose='hands_lap', expr='smile', look=[9.6, 2.08, 1.0])
MAX_BG = mk(MAX, pos=[9.6, 2.08, 0.45], rz=180, legs='sit', pose='eat', expr='happy', look=[9.0, 3.3, 1.1])
RSTOP = [5.95, 1.55, 0]
RSF = face(RSTOP, CF)
KEYS_ON = {'prop': 'PROP_Keys', 'pos': [5.55, 2.85, 0.766], 'rz': 25, 'scale': 1.5}
CAF = dict(set='college')
# "At college, you're determined to act like everything is normal."
shot(C(105), W(105, 3), dict(pos=[11.0, 0.7, 2.4], target=[5.6, 4.0, 0.9], lens=22, fstop=5.6, motion='truck_l', amt=1.3),
     [mk(FC, expr='nervous', look=[5.3, 2.0, 1.0]), mk(LC, expr='neutral', look='finn'), mk(MIA_BG), mk(MAX_BG)], dust=60, **CAF)
shot(W(105, 3), C(106), dict(on='finn', frame='MCU', az=-15, lens=45, fstop=1.8, focus='finn', motion='push'),
     [mk(FC, pose='hands_lap', expr='nervous', look='leo', keys=[[0.8, {'expr': 'smile'}]]), mk(LC, expr='neutral', look='finn')], **CAF)
# "You're sitting with Leo when Rosie walks past, stops,"
t = shot(C(106), W(106, 9), dict(pos=[3.9, 0.55, 1.3], target=[5.4, 2.7, 1.0], lens=28, fstop=2.8, focus='finn', motion='truck_r'),
         [mk(FC, pose='hands_lap', expr='smile', look='leo'), mk(LC, expr='happy', look='finn', keys=[[0.3, {'pose': 'eat'}]]),
          mk(ROS, pos=[3.0, 1.3, 0], rz=-90, pose='relaxed', expr='smile', look=None, walk=[[W(106, 5) - C(106), W(106, 8) - C(106), RSTOP]],
             walk_turn=RSF)], **CAF)
# "and casually drops a set of keys onto your table."  (insert)
d0 = W(106, 9); d1 = C(107)
shot(d0, d1, dict(pos=[5.95, 2.35, 1.15], target=[5.55, 2.85, 0.77], lens=40, fstop=2.0, motion='push', amt=1.4),
     [mk(FC, pose='hands_lap', expr='neutral', look='leo')],
     items=[dict(KEYS_ON, scale=1.5, path=[[0.0, [5.75, 2.55, 1.25]], [W(106, 15) - d0, [5.7, 2.6, 1.15]], [W(106, 15) - d0 + 0.25, [5.55, 2.85, 0.766]]],
                 spin=[0, 0, 200], rot=[60, 0, 0], rot_end=[0, 0, 25])], **CAF)
RCOL = mk(ROS, pos=RSTOP, rz=RSF, pose='relaxed')
# R "Babe, you left these on the kitchen counter."
shot(C(107), C(108), dict(on='rosie', frame='MCU', az=-20, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(RCOL, expr='smile', look='finn', speaks='R', keys=[[1.6, {'expr': 'cat'}]]), mk(FC, expr='neutral', look='rosie')], items=[KEYS_ON], **CAF)
# "Leo stops chewing."
shot(C(108), C(109), dict(on='leo', frame='MCU', az=200, lens=45, fstop=1.8, focus='leo', motion='static', punch=[0.5, 1.2]),
     [mk(LC, expr='happy', look=[5.3, 2.7, 0.8], keys=[[0.45, {'expr': 'stunned', 'look': 'rosie'}]]), mk(RCOL, expr='cat', look='finn'), mk(FC, expr='shock', look='rosie')], **CAF)
# "The guy sitting behind you slowly takes off his headphones."
k0 = C(109)
shot(C(109), C(110), dict(on='kai', frame='MCU', az=12, lens=45, fstop=1.6, focus='kai', motion='push', amt=1.3),
     [mk(KC, expr='neutral', look=[5.3, 5.0, 0.8], wear=[{'prop': 'PROP_Acc_Headphones', 'off': W(109, 7) - k0}],
         keys=[[W(109, 5) - k0, {'pose': 'hands_up'}], [W(109, 8) - k0, {'pose': 'hands_lap', 'expr': 'shock', 'look': [5.7, 2.0, 1.2]}]]),
      mk(FC, expr='shock', look='rosie')], **CAF)
# "You stare at Rosie."
shot(C(110), C(111), dict(on='finn', frame='CU', az=-8, lens=60, fstop=1.6, focus='finn', motion='push', amt=1.5),
     [mk(FC, expr='blank', look='rosie'), mk(RCOL, expr='cat', look='finn')], items=[KEYS_ON], **CAF)
# F "What did you just call me?"
shot(C(111), C(112), dict(on='finn', frame='MCU', az=25, lens=45, fstop=1.8, focus='finn', motion='truck_l'),
     [mk(FC, expr='stunned', look='rosie', speaks='F'), mk(RCOL, expr='smile', look='finn')], items=[KEYS_ON], **CAF)
# R "Finn."
shot(C(112), C(113), dict(on='rosie', frame='CU', az=-12, lens=55, fstop=1.6, focus='rosie', motion='push'),
     [mk(RCOL, expr='smile', look='finn', speaks='R'), mk(FC, expr='stunned', look='rosie')], **CAF)
# F "No, before that."
shot(C(113), C(114), dict(on='finn', frame='MCU', az=-30, lens=45, fstop=1.8, focus='finn', motion='push'),
     [mk(FC, expr='deadpan', look='rosie', speaks='F', pose='point'), mk(RCOL, expr='smile', look='finn')], items=[KEYS_ON], **CAF)
# "She smiles."
shot(C(114), C(115), dict(on='rosie', frame='CU', az=8, lens=60, fstop=1.6, focus='rosie', motion='push', amt=1.4),
     [mk(RCOL, expr='neutral', look='finn', keys=[[0.2, {'expr': 'smirk'}]]), mk(FC, expr='deadpan', look='rosie')], **CAF)
# R "See you at home!"
shot(C(115), C(116), dict(on='rosie', frame='MS', az=-15, lens=35, fstop=2.0, focus='rosie', motion='truck_r'),
     [mk(RCOL, expr='happy', look='finn', speaks='R', pose='small_wave'), mk(FC, expr='stunned', look='rosie')], **CAF)
# "And she walks away."
w0 = C(116)
shot(C(116), C(117), dict(pos=[4.3, 4.2, 1.2], target=[6.4, 1.6, 1.0], lens=26, fstop=2.8, focus='rosie', motion='static'),
     [mk(RCOL, pose='relaxed', expr='happy', look=None, walk=[[0.1, 2.0, [9.3, 1.3, 0]]]),
      mk(FC, expr='stunned', look=[7.5, 1.5, 1.2]), mk(LC, expr='stunned', look=[7.5, 1.5, 1.2])], items=[KEYS_ON], **CAF)
# "Leo grabs your shoulders."  (Finn's POV, Leo reaching across the table)
POV = dict(pos=[5.3, 3.2, 1.22], target=[5.3, 2.08, 1.08], lens=28, fstop=2.4, focus='leo')
shot(C(117), C(118), dict(POV, motion='push', amt=1.6),
     [mk(LC, pose='eat', expr='stunned', look='cam', keys=[[0.35, {'pose': 'arms_forward', 'expr': 'shock'}]])], items=[KEYS_ON], **CAF)
# L "BRO. WHAT HAPPENED LAST NIGHT?"
shot(C(118), C(119), dict(POV, lens=24, motion='static', shake=6, punch=[0.1, 1.2]),
     [mk(LC, pose='arms_forward', expr='shock', look='cam', speaks='L')], items=[KEYS_ON], **CAF)
# F "NOTHING!"
shot(C(119), C(120), dict(on='finn', frame='CU', az=15, lens=50, fstop=1.6, focus='finn', motion='static', shake=5, roll=-6),
     [mk(FC, expr='flustered', look='leo', speaks='F', pose='hands_up'), mk(LC, pose='arms_forward', expr='shock', look='finn')], **CAF)
# L "YOU GUYS SLEPT TOGETHER?"
shot(C(120), C(121), dict(POV, lens=24, motion='static', shake=8, punch=[0.3, 1.3]),
     [mk(LC, pose='arms_forward', expr='shock', look='cam', speaks='L')], items=[KEYS_ON], **CAF)
# F "JUST SLEPT!"
shot(C(121), C(122), dict(on='finn', frame='CU', az=-15, lens=55, fstop=1.6, focus='finn', motion='static', shake=5, punch=[0.1, 1.25], roll=6),
     [mk(FC, expr='flustered', look='leo', speaks='F', pose='hands_up'), mk(LC, pose='arms_forward', expr='shock', look='finn')], **CAF)
# "By lunchtime, three different people have asked if you're dating Rosie."
q1 = C(122); q2 = C(122); q3 = C(122)
# "One guy actually congratulates you."
MX = [5.95, 3.55, 0]

# =======================================================================================================
# COLLEGE: Jace in the hallway  lines 134-146
# =======================================================================================================
HALL = dict(set='college')
JL = [23.2, 2.95, 0]                      # leaning by the lockers / notice board
JA = mk(JACE, pos=JL, rz=face(JL, [20.0, 1.2]), pose='arms_crossed')
# "and somehow always wearing clothes that look more expensive than your entire house."
FHP = [21.2, 1.7, 0]
# "He walks up to you after class."
DOORP = [18.4, 3.0, 0]
FH2 = [19.9, 1.85, 0]; JH2 = [20.85, 1.85, 0]
w0 = C(122)
FJ = mk(FINN, pos=FH2, rz=90, pose='idle'); JJ = mk(JACE, pos=JH2, rz=-90, pose='relaxed')
# J "Don't get too comfortable, man. She gets bored easily."
j0 = C(122)

# =======================================================================================================
# HOME: the couch  lines 147-170
# =======================================================================================================
TV = [5.3, 4.72, 1.0]
RLY = [6.18, 1.3, 0.45]                   # Rosie just lying on the couch (no pillow, the user): knees up, head on the left armrest via a chin tilt (neck)
RL = mk(ROS_E, pos=RLY, rz=90, rx=-74, neck=30, pose='lie', legs='knees_up')
PIL_SUP = {'prop': 'PROP_Pillow', 'pos': [4.91, 1.3, 0.561], 'rot': [0, 16.7, 0]}   # head pillow: tilted, top surface under the back of her head / shoulders      # cushion under her shoulders (the seat is ~1 m between the arms)
RHD = [4.886, 1.3, 0.75]                   # her head centre (measured, couch pose, no pillow)
FHOME = [3.75, 2.05, 0]
FH = mk(FINN, pos=FHOME, rz=face(FHOME, [4.6, 1.3]), pose='idle')
# "When you get home, Rosie is lying across your couch, watching TV."
h0 = C(122)
shot(C(122), W(122, 4), dict(pos=[1.6, 2.8, 1.6], target=[1.0, 0.2, 1.1], lens=28, fstop=2.8, focus='finn', motion='push'),
     [mk(FINN, pos=[0.85, -0.45, 0], rz=180, pose='idle', expr='sleepy', look=None,
         walk=[[0.0, 0.8, [0.8, 0.55, 0]], [0.8, 1.46, [1.0, 1.25, 0]]])],      # in from the corridor through the left half of the doorway,
     rot_keys=[[0.0, 'Door_Front_Hinge', -70]])                                  # clear of the open door (it swings into the room on the right)
shot(W(122, 4), C(123), dict(pos=[4.6, 3.1, 1.35], target=[5.0, 1.3, 0.7], lens=24, fstop=3.2, focus='rosie', motion='truck_l'),
     [mk(RL, expr='happy', look=TV)])
# R "Hey, husband. What's for dinner?"
shot(C(123), C(124), dict(pos=[5.65, 2.2, 1.4], target=RHD, lens=38, fstop=1.8, focus='rosie', motion='push'),
     [mk(RL, expr='tease', look='finn', speaks='R', keys=[[1.2, {'expr': 'smile'}]]), mk(FH, expr='deadpan', look='rosie')])
# F "Can you stop calling me that?"
shot(C(124), C(125), dict(on='finn', frame='MCU', az=25, el=-6, lens=45, fstop=1.8, focus='finn', motion='push'),
     [mk(FH, expr='annoyed', look='rosie', speaks='F'), mk(RL, expr='smile', look='finn')])
# R "Why? Are you divorcing me already?"
shot(C(125), C(126), dict(pos=[5.55, 2.25, 1.35], target=RHD, lens=40, fstop=1.8, focus='rosie', motion='truck_r'),
     [mk(RL, expr='pout', look='finn', speaks='R', keys=[[1.4, {'expr': 'shy'}]]), mk(FH, expr='annoyed', look='rosie')])
# R "We've been married for six hours!"
shot(C(126), C(127), dict(pos=[5.6, 2.1, 1.3], target=RHD, lens=40, fstop=1.8, focus='rosie', motion='static', punch=[0.3, 1.15]),   # her line (the user)
     [mk(RL, expr='shy', look='finn', speaks='R', keys=[[0.9, {'expr': 'blush'}]]), mk(FH, expr='flustered', look='rosie')])   # shy, not crying (the user)
# R "And you've never taken me on a date. Terrible husband."
shot(C(127), C(128), dict(pos=[5.65, 2.2, 1.4], target=RHD, lens=38, fstop=1.8, focus='rosie', motion='push', amt=1.3),
     [mk(RL, expr='deadpan', look='finn', speaks='R', keys=[[2.2, {'expr': 'tease'}]]), mk(FH, expr='flustered', look='rosie')])
# ---- the pillow fight: ONE trajectory on the part's timeline, shared by the three shots (continuous across the cuts).
# Positions come from measured hands / heads (2026-11-29): Rosie's hands in arms_forward meet over her chest at (5.43, 1.30, 1.17),
# Finn's head centre (3.75, 2.05, 1.34) faces (0.75, -0.66), his hands in arms_forward hold at (4.07, 1.77, 1.02), 0.38 apart.
# The pillow (0.58 x 0.36 x 0.14, origin on its bottom face) never enters a head: it stops on the face surface + a hair margin.
import math as _m
def _euler(X, Y):
    """XYZ euler (deg) of a frame with local X / Y axes given in world (Z = X x Y)"""
    nx = _m.sqrt(sum(v * v for v in X)); X = [v / nx for v in X]
    d = sum(a * b for a, b in zip(X, Y)); Y = [b - d * a for a, b in zip(X, Y)]; ny = _m.sqrt(sum(v * v for v in Y)); Y = [v / ny for v in Y]
    Z = [X[1] * Y[2] - X[2] * Y[1], X[2] * Y[0] - X[0] * Y[2], X[0] * Y[1] - X[1] * Y[0]]
    R = [[X[0], Y[0], Z[0]], [X[1], Y[1], Z[1]], [X[2], Y[2], Z[2]]]
    b_ = -_m.asin(max(-1, min(1, R[2][0]))); a_ = _m.atan2(R[2][1], R[2][2]); c_ = _m.atan2(R[1][0], R[0][0])
    return [round(_m.degrees(a_), 1), round(_m.degrees(b_), 1), round(_m.degrees(c_), 1)]
DF = [0.75, -0.66, 0.0]                                   # Finn's facing (toward the couch)
FHC_ = [3.752, 2.047, 1.34]                               # Finn's head centre
ROT_FLAT = [0.0, 0.0, 0.0]
def _facing(n):
    """pillow rotation whose flat side (local Z) points along -n, i.e. pressed flat onto a face with normal n"""
    Zt = [-v for v in n]                                   # X = up x Zt (horizontal), Y = Zt x X
    X = [-Zt[1], Zt[0], 0.0]; nx = _m.sqrt(X[0] ** 2 + X[1] ** 2); X = [X[0] / nx, X[1] / nx, 0.0]
    Y = [Zt[1] * X[2] - Zt[2] * X[1], Zt[2] * X[0] - Zt[0] * X[2], Zt[0] * X[1] - Zt[1] * X[0]]
    return _euler(X, Y)
# measured at the impact frames (face sprites vs head mesh, 2026-11-29)
FIN_HC = [3.79, 2.023, 1.329]; FIN_N = [0.766, -0.577, -0.282]      # Finn's head centre / face normal (looking down at her)
ROS_HC = [4.886, 1.3, 0.747]; ROS_N = [0.014, 0.0, 1.0]              # Rosie's (lying on the couch, no pillow: face straight up)
ROT_HITF = _facing(FIN_N)
P_HITF = [FIN_HC[i] + FIN_N[i] * (0.24 + 0.14) for i in range(3)]      # pillow's near face 0.24 from his head centre (radius 0.2 + hair)
ROT_HOLD = _euler([-0.13, 0.11, 0.98], [0.653, 0.757, 0.0])            # upright between his hands, top leaning a little toward him
P_HOLD = [4.07 + DF[0] * 0.07, 1.773 + DF[1] * 0.07, 1.022]              # centred between his hands (the pillow's origin is its centre along its length)
P_CHEST = [3.917 + DF[0] * 0.07, 1.906 + DF[1] * 0.07, 0.979]            # pulled in to the chest (hug_book hands)
ROT_FACE = _facing(ROS_N)                                 # lying flat on Rosie's face
P_FACE = [ROS_HC[i] + ROS_N[i] * (0.235 + 0.14) for i in range(3)]
P_CHESTR = [5.3, 1.3, 0.823]; ROT_CHESTR = _euler([0.0, 1.0, 0.0], [-0.956, 0.0, 0.292])   # across her chest, tilted with it (top z 0.855 at x 5.2 -> 0.793 at 5.4)   # its near face rests 0.235 from her head centre (on the face, not in it)
T1 = W(128, 1)                                            # "throws"
PILLOW = [
    [T1 - 0.55, [5.45, 1.30, 0.795], ROT_FLAT],           # on her belly (top z 0.79)
    [T1 - 0.20, [5.33, 1.30, 1.068], ROT_FLAT],           # lifted between her hands (arms_forward, measured: mid 5.33, 1.30, 1.14)
    [T1 + 0.05, [5.05, 1.46, 1.38], [20, 0, -25]],        # thrown: up and toward Finn
    [T1 + 0.25, [4.50, 1.65, 1.45], [55, 0, -80]],
    [T1 + 0.42, P_HITF, ROT_HITF],                        # hits his face (flat, on the surface)
    [T1 + 0.52, [P_HITF[i] + FIN_N[i] * 0.08 + (0, 0, 0.05)[i] for i in range(3)], ROT_HITF],   # little bounce back off his face
    [T1 + 0.85, P_HOLD, ROT_HOLD],                        # drops into his hands
    [W(129, 1), P_HOLD, ROT_HOLD],                        # "throw": still holding it
    [W(129, 3) - 0.05, P_CHEST, ROT_HOLD],                # pulls it in to the chest ("back")
    [W(129, 3) + 0.30, P_HOLD, ROT_HOLD],                 # pushes it out: release
    [W(129, 3) + 0.55, [4.62, 1.55, 1.42], [30, 15, -60]],
    [W(130, 1) - 0.12, [P_FACE[i] + ROS_N[i] * 0.22 for i in range(3)], ROT_FACE],   # comes down onto her face from the front
    [W(130, 1), P_FACE, ROT_FACE],                        # "hits": flat on her face
    [W(130, 1) + 0.12, [P_FACE[i] + ROS_N[i] * 0.04 for i in range(3)], ROT_FACE],
    [W(130, 1) + 0.45, P_CHESTR, ROT_CHESTR],             # ...and flops down onto her chest (her dizzy face stays visible)
]
def pillow_for(t0, t1):
    """the PILLOW trajectory as an item path for a shot [t0, t1] (keys just outside the shot keep the motion continuous)"""
    pts = [p for p in PILLOW]
    inside = [i for i, p in enumerate(pts) if t0 - 1e-6 <= p[0] <= t1 + 1e-6]
    lo = max(0, (inside[0] if inside else 0) - 1); hi = min(len(pts), (inside[-1] if inside else len(pts) - 1) + 2)
    sel = pts[lo:hi] if inside else [max((p for p in pts if p[0] <= t0), key=lambda p: p[0], default=pts[0])]
    return dict(prop='PROP_Pillow', pos=sel[0][1], path=[[p[0] - t0, p[1], p[2]] for p in sel], linear=True)
# "She throws a pillow at you."
p0 = C(128)
shot(C(128), C(129), dict(pos=[5.55, 0.55, 1.55], target=[3.85, 1.95, 1.05], lens=28, fstop=3.0, focus='finn', motion='static', punch=[T1 + 0.42 - p0, 1.12]),   # behind the couch, over Rosie: the pillow hits his face square on
     [mk(RL, expr='tease', look='finn', keys=[[T1 - 0.45 - p0, {'pose': 'arms_forward'}], [T1 + 0.05 - p0, {'pose': 'point'}], [T1 + 0.6 - p0, {'pose': 'lie', 'expr': 'laugh'}]]),
      mk(FH, expr='deadpan', look='rosie', keys=[[T1 + 0.42 - p0, {'expr': 'grit'}], [T1 + 0.62 - p0, {'pose': 'arms_forward'}], [T1 + 1.0 - p0, {'expr': 'annoyed'}]])],
     items=[pillow_for(C(128), C(129))])
# "You throw it back."
q0 = C(129)
shot(C(129), C(130), dict(on='finn', frame='MS', az=-30, lens=32, fstop=2.2, focus='finn', motion='truck_r'),
     [mk(FH, pose='arms_forward', expr='annoyed', look='rosie', keys=[[W(129, 3) - 0.05 - q0, {'pose': 'hug_book', 'expr': 'grit'}], [W(129, 3) + 0.3 - q0, {'pose': 'arms_forward', 'expr': 'angry'}]]),
      mk(RL, expr='laugh', look='finn', keys=[[W(129, 3) + 0.3 - q0, {'expr': 'surprised'}]])],
     items=[pillow_for(C(129), C(130))])
# "It hits her directly in the face."
m0 = C(130)
shot(C(130), C(131), dict(pos=[5.75, 2.15, 1.6], target=[5.0, 1.3, 1.0], lens=32, fstop=2.0, focus='rosie', motion='static', punch=[W(130, 1) - m0, 1.25]),   # in front of her face
     [mk(RL, expr='surprised', look='finn', keys=[[W(130, 1) - 0.15 - m0, {'look': None}], [W(130, 1) - m0, {'expr': 'dizzy'}]])],
     items=[pillow_for(C(130), C(131))])
PIL_ON = dict(prop='PROP_Pillow', pos=P_CHESTR, rot=ROT_CHESTR)
# "There's a moment of silence."
shot(C(131), C(132), dict(pos=[4.2, 3.3, 1.5], target=[4.8, 1.5, 0.95], lens=26, fstop=2.8, focus='rosie', motion='static'),
     [mk(RL, pose='lie', expr='dizzy', look=None), mk(FH, pose='idle', expr='blank', look='rosie')], items=[PIL_ON])
# "Then she slowly stands up."
u0 = C(132)
shot(C(132), C(133), dict(pos=[3.7, 1.5, 0.45], target=[4.75, 1.75, 1.2], lens=26, fstop=2.4, focus='rosie', motion='crane_up', amt=1.5),
     [mk(RL, pose='lie', expr='closed', look=None, keys=[[0.4, {'rx': 0, 'rz': face([4.75, 1.75], FHOME), 'pos': [4.75, 1.75, 0], 'ease': 26, 'legs': 'stand', 'expr': 'angry', 'look': 'finn'}]]),
      mk(FH, pose='idle', expr='nervous', look='rosie')],
     items=[dict(prop='PROP_Pillow', pos=P_CHESTR, path=[[0.0, P_CHESTR, ROT_CHESTR], [0.35, P_CHESTR, ROT_CHESTR], [0.7, [5.4, 1.75, 0.5], [60, 0, 90]], [1.0, [5.3, 1.95, 0.0], [0, 0, 110]]], linear=True)])
RST = mk(ROS_E, pos=[4.75, 1.75, 0], rz=face([4.75, 1.75], FHOME), pose='idle')
PIL_FLOOR = dict(prop='PROP_Pillow', pos=[4.4, 1.75, 0.0], rz=20)
# R "Run."
shot(C(133), C(134), dict(on='rosie', frame='CU', az=10, el=-10, lens=50, fstop=1.6, focus='rosie', motion='static', punch=[0.15, 1.3], roll=-8),
     [mk(RST, expr='angry', look='finn', speaks='R'), mk(FH, expr='shock', look='rosie')], items=[PIL_FLOOR])
# "She chases you around the living room,"  (wide: both running)
c0 = C(134)
shot(C(134), W(134, 7), dict(pos=[3.4, 4.6, 2.2], target=[5.2, 2.2, 0.6], lens=20, fstop=4.0, motion='truck_r', amt=1.2),
     [mk(FINN, pos=FHOME, rz=-60, pose='idle', expr='flustered', look=None,
         walk=[[0.0, 1.0, [4.4, 3.35, 0], {'run': True}], [1.0, 2.1, [6.4, 3.35, 0], {'run': True}], [2.1, 3.0, [6.3, 2.0, 0], {'run': True}]]),
      mk(RST, expr='angry', look='finn',
         walk=[[0.4, 1.5, [4.2, 3.0, 0], {'run': True}], [1.5, 2.6, [5.9, 3.3, 0], {'run': True}], [2.6, 3.5, [6.15, 2.45, 0], {'run': True}]])],
     items=[PIL_FLOOR])
# "grabs the back of your hoodie,"
GF = [5.55, 2.05, 0]; GR = [5.95, 2.4, 0]
shot(W(134, 7), W(134, 10), dict(on='rosie', frame='MS', az=40, lens=32, fstop=2.0, focus='rosie', motion='push', shake=2),
     [mk(FINN, pos=GF, rz=face(GF, [4.6, 1.3]), pose='hands_up', expr='flustered', look=None),
      mk(ROS_E, pos=GR, rz=face(GR, GF), pose='grab_arm', expr='laugh', look='finn')], items=[PIL_FLOOR])
# "and somehow you both end up falling onto the couch."
FLY = [5.95, 1.47, 0.60]; ROT = [6.10, 1.47, 0.70]    # centred on the seat (x 4.45-6.10, y 1.30-1.65, top ~0.49): Finn flat on his back, Rosie face down on top, up on his chest (2026-12-01: was 6.30/0.66 = lying on his legs)
f0 = W(134, 10)
fall_t = 0.3                           # they fall right away (no frozen wait for the word 'couch')
shot(W(134, 10), C(135), dict(pos=[4.7, 3.3, 1.5], target=[5.3, 1.4, 0.7], lens=24, fstop=3.0, focus='finn', motion='static', punch=[fall_t + 0.1, 1.15]),
     [mk(FINN, pos=GF, rz=face(GF, [4.6, 1.3]), pose='hands_up', expr='flustered', look=None,
         keys=[[fall_t, {'pos': FLY, 'rz': 90, 'rx': -88, 'ease': 8, 'pose': 'lie', 'legs': 'stand', 'expr': 'dizzy'}]]),
      mk(ROS_E, pos=GR, rz=face(GR, GF), pose='grab_arm', expr='laugh', look=None,
         keys=[[fall_t + 0.08, {'pos': ROT, 'rz': -90, 'rx': 76, 'ease': 8, 'pose': 'lie', 'legs': 'stand', 'expr': 'laugh'}]])], items=[PIL_FLOOR])
FL = mk(FINN, pos=FLY, rz=90, rx=-88, pose='lie', legs='stand')
RO = mk(ROS_E, pos=ROT, rz=-90, rx=76, pose='lie', legs='stand')     # legs straight along his (user: no folded-up legs)
# heads on the couch: Finn (4.62, 1.47, 0.65) face up, Rosie on top (4.81, 1.47, 1.02) face down (0.42 apart); no camera inside a head
SIDE = dict(pos=[4.75, 3.2, 1.4], target=[5.2, 1.47, 0.78], lens=26, fstop=2.0, focus='rosie')
FPOV = dict(pos=[4.76, 2.15, 0.82], target=[4.81, 1.47, 1.00], lens=32, fstop=2.2, focus='rosie', roll=-75)   # low in front: Rosie's face (rolled so her face reads upright)
RPOV = dict(pos=[4.68, 2.1, 1.25], target=[4.62, 1.47, 0.68], lens=32, fstop=2.2, focus='finn', roll=-75)    # above in front: Finn's face (rolled upright)
# "She's on top of you, laughing."
shot(C(135), C(136), dict(SIDE, motion='push'), [mk(RO, expr='laugh', look=None), mk(FL, expr='laugh', look=None)], items=[PIL_FLOOR])
# "You're laughing too."
shot(C(136), C(137), dict(RPOV, motion='push'), [mk(FL, expr='laugh', look='cam')])
# "Then she stops."
shot(C(137), C(138), dict(FPOV, motion='static'), [mk(RO, expr='laugh', look='cam', keys=[[0.35, {'expr': 'neutral'}]])], dust=40)
# "You're looking at her."
shot(C(138), C(139), dict(RPOV, motion='push', amt=1.3), [mk(FL, expr='blush', look='cam')])
# "She's looking at you."
shot(C(139), C(140), dict(FPOV, motion='push', amt=1.3), [mk(RO, expr='blush', look='cam')], dust=60)
# "For once, she doesn't have a joke."
shot(C(140), C(141), dict(SIDE, pos=[5.0, 2.7, 1.15], lens=32, motion='push', amt=1.5), [mk(RO, expr='blush', look=None), mk(FL, expr='blush', look=None)])
# R "Finn..."
shot(C(141), C(142), dict(FPOV, lens=32, motion='push'), [mk(RO, expr='shy', look='cam', speaks='R')])
# F "Yeah?"
shot(C(142), C(143), dict(RPOV, lens=34, motion='push'), [mk(FL, expr='blush', look='cam', speaks='F')])
# "Her eyes briefly move down to your lips."
shot(C(143), C(144), dict(FPOV, lens=32, motion='push', amt=1.5), [mk(RO, expr='dreamy', look='cam', keys=[[0.6, {'expr': 'sleepy'}], [1.6, {'expr': 'dreamy'}]])], dust=80)

# =======================================================================================================
# LEO WITH PIZZA  lines 171-179
# =======================================================================================================
DOOR_IN = dict(pos=[1.65, 2.0, 1.45], target=[1.0, 0.0, 1.1], lens=30, fstop=2.4)
# "And then someone bangs on the front door."
shot(C(144), W(144, 5), dict(SIDE, motion='static'), [mk(RO, expr='dreamy', look=None, keys=[[0.6, {'expr': 'shock'}]]),
                                                      mk(FL, expr='blush', look=None, keys=[[0.6, {'expr': 'shock'}]])])
shot(W(144, 5), C(145), dict(DOOR_IN, motion='static', shake=6, punch=[0.1, 1.15]), [])
# L "YO, FINN! I BROUGHT PIZZA!"
shot(C(145), W(145, 3), dict(DOOR_IN, motion='push', shake=4), [])
shot(W(145, 3), C(146), dict(SIDE, motion='static', punch=[0.2, 1.2]),
     [mk(RO, expr='shock', look=[1.0, 0.2, 1.1]), mk(FL, expr='shock', look=[1.0, 0.2, 1.1])])
# "Leo."
shot(C(146), C(147), dict(RPOV, lens=34, motion='static'), [mk(FL, expr='deadpan', look=None)])
# "Of course it's Leo."
shot(C(147), C(148), dict(RPOV, lens=40, motion='push', amt=1.5), [mk(FL, expr='annoyed', look=None)])
# "Rosie gets up, fixes her hair, and walks toward the kitchen."
r0 = C(148)
shot(C(148), C(149), dict(pos=[3.4, 3.4, 1.45], target=[4.6, 1.5, 0.9], lens=24, fstop=3.0, focus='rosie', motion='truck_l'),
     [mk(RO, expr='flustered', look=None,
         keys=[[0.35, {'rx': 0, 'rz': 180, 'pos': [5.25, 1.62, 0.47], 'legs': 'sit', 'ease': 9, 'pose': 'hands_lap'}],          # pushes up to sitting on the front edge (Finn lies behind her)
               [0.95, {'pos': [5.35, 1.95, 0], 'legs': 'stand', 'rz': 150, 'ease': 8, 'pose': 'idle'}],                             # stands up
               [W(148, 3) - r0, {'pose': 'facepalm', 'expr': 'shy'}],
               [W(148, 6) - r0, {'pose': 'relaxed'}]],
         walk=[[W(148, 7) - r0, C(149) - r0, [2.6, 2.1, 0]]]),
      mk(FL, expr='annoyed', look=None)])
# "You open the door."
LEOP = [1.0, -0.8, 0]
FDOOR = [1.75, 0.65, 0]      # clear of the front door's swing (hinge x 1.475, opens into the room to ~(1.3, 0.9))
LEOD = mk(LEO, pos=LEOP, rz=180, pose='hug_book')        # boxes gripped at his chest (hands 0.31 apart, box 0.36 wide)
# measured Leo hands: hug_book mid (1.004, -0.584, 0.956); arms_forward mid (1.008, -0.384, 0.995)
PZ = [dict(prop='PROP_PizzaBox', pos=[1.004, -0.584, 0.911]), dict(prop='PROP_PizzaBox', pos=[1.004, -0.584, 0.956], rz=8)]
o0 = C(149)
shot(C(149), C(150), dict(pos=[0.45, 1.6, 1.55], target=[1.0, -0.65, 1.15], lens=28, fstop=2.4, focus='leo', motion='push'),   # through the doorway (sight line crosses the wall inside the opening), Finn to the right
     [mk(FINN, pos=FDOOR, rz=face(FDOOR, LEOP[:2]), pose='idle', expr='annoyed', look='leo'), mk(LEOD, expr='bigsmile', look='finn')],
     rot_keys=[[0.6, 'Door_Front_Hinge', -80]], items=PZ)
# "Leo holds up two pizza boxes."
PZU = [dict(prop='PROP_PizzaBox', pos=[1.004, -0.584, 0.911], path=[[0.0, [1.004, -0.584, 0.911]], [0.1, [1.004, -0.584, 0.911]], [0.4, [1.008, -0.384, 1.025]]]),
       dict(prop='PROP_PizzaBox', pos=[1.004, -0.584, 0.956], rz=8, path=[[0.0, [1.004, -0.584, 0.956]], [0.1, [1.004, -0.584, 0.956]], [0.4, [1.008, -0.384, 1.07]]])]   # lifted onto his outstretched hands
shot(C(150), C(151), dict(pos=[0.7, 1.45, 1.3], target=[1.0, -0.8, 1.2], lens=32, fstop=2.0, focus='leo', motion='static', punch=[0.4, 1.12]),
     [mk(LEOD, expr='happy', look='finn', keys=[[0.4, {'pose': 'arms_forward', 'expr': 'bigsmile'}]]), mk(FINN, pos=FDOOR, rz=face(FDOOR, LEOP[:2]), pose='idle', expr='annoyed', look='leo')],
     set_rot={'Door_Front_Hinge': -80}, items=PZU)
PZH = [dict(prop='PROP_PizzaBox', pos=[1.008, -0.384, 1.025]), dict(prop='PROP_PizzaBox', pos=[1.008, -0.384, 1.07], rz=8)]   # resting on his hands
# L "Why do you look like you wanna punch me?"
shot(C(151), C(152), dict(pos=[0.85, 0.95, 1.45], target=[1.0, -0.8, 1.35], lens=45, fstop=1.8, focus='leo', motion='push'),
     [mk(LEOD, pose='arms_forward', expr='curious', look='finn', speaks='L'), mk(FINN, pos=FDOOR, rz=face(FDOOR, LEOP[:2]), pose='idle', expr='annoyed', look='leo')],
     set_rot={'Door_Front_Hinge': -80}, items=PZH)
# "You genuinely do."
shot(C(152), C(153), dict(pos=[2.05, 0.05, 1.45], target=[1.72, 0.62, 1.25], lens=26, fstop=2.8, focus='finn', motion='static', punch=[0.2, 1.12], roll=6),   # inside the room (the auto CU sat in the front wall)
     [mk(FINN, pos=FDOOR, rz=face(FDOOR, LEOP[:2]), pose='idle', expr='angry', look='leo'), mk(LEOD, pose='arms_forward', expr='curious', look='finn')],
     set_rot={'Door_Front_Hinge': -80}, items=PZH)


# ---- the rest of the story (lines 180-515): exec'd by shots.py after the college -> pizza block.
# Uses C / W / face / mk / nshot from shots.py.  Apartment + college layouts: docs/library.md.

FINN = dict(id='finn', model='blonde_boy', props={'outfit': 0})                                     # teal hoodie
FINN_N = dict(id='finn', model='blonde_boy', props={'outfit': 1, 'pajamas': 1, 'duck_print': 0})   # sleep clothes
ROS_HD = dict(id='rosie', model='girl_lead', props={'outfit': 1, 'barefoot': 1})                   # Finn's hoodie, barefoot
ROS_J = dict(id='rosie', model='girl_lead', props={'outfit': 0, 'barefoot': 0})                    # jacket + skirt
ROS_E = dict(id='rosie', model='girl_lead', props={'outfit': 0, 'barefoot': 1})                    # jacket, at home
ROS_D = dict(id='rosie', model='girl_lead', props={'outfit': 0, 'barefoot': 0, 'dress': 1})        # the green dress
LEO = dict(id='leo', model='leo', props={})
JACE = dict(id='jace', model='jace', props={})
KAI = dict(id='kai', model='student_kai', props={})
MAX = dict(id='max', model='student_max', props={})
MIA = dict(id='mia', model='student_mia', props={})
NI = dict(light='night')
CO = dict(set='college')
CON = dict(set='college', light='night')
TV = [5.3, 4.72, 1.0]
RLY = [6.18, 1.3, 0.45]                   # Rosie just lying on the couch (no pillow, the user): knees up, head on the left armrest via a chin tilt (neck)

# =======================================================================================================
# THE NEXT FEW DAYS  lines 180-186
# =======================================================================================================
# "Over the next few days, Rosie slowly takes over your entire life."
shot(C(153), C(154), dict(pos=[3.3, 0.45, 1.75], target=[5.3, 2.6, 0.7], lens=22, fstop=4.0, motion='truck_r', amt=1.3),
     [mk(ROS_HD, pos=RLY, rz=90, rx=-74, neck=30, pose='lie', legs='knees_up', expr='happy', look=TV),
      mk(FINN, pos=[4.0, 3.2, 0], rz=face([4.0, 3.2], [4.6, 1.3]), pose='idle', expr='deadpan', look='rosie')], dust=60)
# "And your bed now has six decorative pillows that apparently you're not allowed to sleep on."
DECO = {'prop': 'PROP_DecoPillows', 'pos': [9.35, 4.45, 0.6], 'rz': 0}
# "Every morning, you make two coffees instead of one."
IF = [1.75, 2.0, 0]; IR = [2.55, 2.05, 0]
shot(C(154), W(154, 4), dict(on='finn', frame='MS', az=-15, lens=35, fstop=2.0, focus='finn', motion='truck_r'),
     [mk(FINN_N, pos=[1.75, 3.72, 0], rz=180, pose='two_cups', expr='sleepy', look=[1.75, 4.6, 0.95], hold={'R': 'K_FinnMug', 'L': 'K_TopMug1'})], dust=70)   # a mug by the handle in each hand
shot(W(154, 4), C(155), dict(on=['finn', 'rosie'], frame='MS', az=0, lens=32, fstop=2.2, focus='rosie', motion='push'),
     [mk(FINN_N, pos=IF, rz=0, pose='hold_cup', expr='smile', look='rosie', hold={'R': 'K_FinnMug'}),
      mk(ROS_HD, pos=IR, rz=-15, pose='hold_cup', expr='happy', look='finn', hold={'R': 'K_TopMug1'}, keys=[[0.8, {'pose': 'sip', 'expr': 'closed'}]])])
# "Every evening, you come home a little earlier."
shot(C(155), C(156), dict(pos=[1.6, 2.8, 1.6], target=[1.0, 0.2, 1.1], lens=28, fstop=2.8, focus='finn', motion='push'),
     [mk(FINN, pos=[0.85, -0.45, 0], rz=180, pose='idle', expr='happy', look=None,
         walk=[[0.0, 0.9, [0.8, 0.55, 0]], [0.9, 1.7, [1.05, 1.35, 0]]])],      # through the left half of the doorway, clear of the open door
     rot_keys=[[0.0, 'Door_Front_Hinge', -70]], light='night')

# =======================================================================================================
# THE DUMBEST QUESTIONS (in bed, night)  lines 186-204
# =======================================================================================================
LY = 0.74
QF = mk(FINN_N, pos=[8.85, 3.3, LY], rz=0, rx=-90, pose='lie')
QR = mk(ROS_HD, pos=[9.6, 3.3, LY], rz=0, rx=-90, pose='lie')
QFC = dict(pos=[8.88, 3.95, 1.95], target=[8.88, 4.6, 0.8], lens=30, fstop=1.8, focus='finn')
QRC = dict(pos=[9.6, 3.95, 1.95], target=[9.6, 4.6, 0.8], lens=30, fstop=1.8, focus='rosie')
QTOP = dict(pos=[9.22, 3.15, 2.55], target=[9.22, 4.15, 0.6], lens=24, fstop=4.0)
# "And every night, just when you're about to fall asleep, she asks you the dumbest questions imaginable."
shot(C(156), W(156, 10), dict(QFC, motion='push', amt=1.3), [mk(QF, expr='sleepy', look=None, keys=[[1.6, {'expr': 'closed'}]]), mk(QR, expr='curious', look=None)], **NI)
shot(W(156, 10), C(157), dict(QTOP, motion='push'), [mk(QF, expr='closed', look=None), mk(QR, expr='thinking', look=None, keys=[[1.0, {'look': 'finn', 'expr': 'smile'}]])], **NI)
# R "Finn, would you still like me if I was a worm?"
shot(C(157), C(158), dict(QRC, motion='push'), [mk(QR, expr='curious', look='finn', speaks='R', keys=[[2.0, {'expr': 'happy'}]]), mk(QF, expr='closed', look=None)], **NI)
# F "Go to sleep, Rosie."
shot(C(158), C(159), dict(QFC, motion='static'), [mk(QF, expr='unimpressed', look=None, speaks='F'), mk(QR, expr='happy', look='finn')], **NI)
# R "That wasn't a no."
shot(C(159), C(160), dict(QRC, motion='static', punch=[0.5, 1.2]), [mk(QR, expr='cat', look='finn', speaks='R'), mk(QF, expr='unimpressed', look=None)], **NI)
# "But one night, she asks something different."
shot(C(160), C(161), dict(QTOP, motion='push', amt=1.4), [mk(QF, expr='sleepy', look=None), mk(QR, expr='thinking', look=None, keys=[[1.0, {'expr': 'neutral'}]])], dust=40, **NI)
# R "Have you ever been in love?"
shot(C(161), C(162), dict(QRC, lens=36, motion='push'), [mk(QR, expr='shy', look='finn', speaks='R'), mk(QF, expr='sleepy', look=None)], **NI)
# F "Maybe."
shot(C(162), C(163), dict(QFC, motion='push'), [mk(QF, expr='thinking', look=None, speaks='F'), mk(QR, expr='shy', look='finn')], **NI)
# R "With who?"
shot(C(163), C(164), dict(QRC, motion='static', punch=[0.1, 1.15]), [mk(QR, expr='surprised', look='finn', speaks='R'), mk(QF, expr='thinking', look=None)], **NI)
# F "Someone from college."
shot(C(164), C(165), dict(QFC, lens=38, motion='push'), [mk(QF, expr='blush', look=None, speaks='F'), mk(QR, expr='surprised', look='finn')], **NI)
# "She rolls over to face you."
QR2 = mk(QR, pos=[9.45, 3.3, LY], rz=-12)
shot(C(165), C(166), dict(QTOP, motion='push', amt=1.3), [mk(QR, expr='curious', look='finn', keys=[[0.2, {'pos': [9.45, 3.3, LY], 'rz': -12, 'ease': 10}]]), mk(QF, expr='blush', look=None)], **NI)
# R "Is she pretty?"
shot(C(166), C(167), dict(QRC, pos=[9.45, 3.95, 1.95], target=[9.42, 4.6, 0.8], motion='push'), [mk(QR2, expr='curious', look='finn', speaks='R'), mk(QF, expr='blush', look=None)], **NI)
# F "Really pretty."
shot(C(167), C(168), dict(QFC, motion='push'), [mk(QF, expr='dreamy', look=None, speaks='F'), mk(QR2, expr='curious', look='finn')], **NI)
# R "Prettier than me?"
shot(C(168), C(169), dict(QRC, pos=[9.45, 3.95, 1.95], target=[9.42, 4.6, 0.8], lens=38, motion='push', amt=1.4), [mk(QR2, expr='tease', look='finn', speaks='R'), mk(QF, expr='dreamy', look=None)], **NI)
# F "That's a dangerous question."
shot(C(169), C(170), dict(QFC, motion='truck_l'), [mk(QF, expr='nervous', look='rosie', speaks='F'), mk(QR2, expr='tease', look='finn')], **NI)
# R "Answer it, coward."
shot(C(170), C(171), dict(QRC, pos=[9.45, 3.95, 1.95], target=[9.42, 4.6, 0.8], motion='static', punch=[0.15, 1.15]), [mk(QR2, expr='smirk', look='finn', speaks='R'), mk(QF, expr='nervous', look='rosie')], **NI)
# F "No."
shot(C(171), C(172), dict(QFC, lens=42, motion='push', amt=1.4), [mk(QF, expr='shy', look='rosie', speaks='F'), mk(QR2, expr='smirk', look='finn')], **NI)
# "She smiles and pulls the blanket over her face."
# her duvet: a draped sheet (shot.py drape) over her half of the bed, from past the foot of the bed to her chest, hanging over the side
DRAPE = dict(x=[9.16, 10.33], y0=2.75, mat='M_purple.001')
shot(C(172), C(173), dict(QRC, pos=[9.45, 3.95, 1.95], target=[9.42, 4.6, 0.8], motion='push'),
     [mk(QR2, expr='surprised', look='finn', keys=[[0.3, {'expr': 'blush'}], [1.1, {'expr': 'happy'}]]), mk(QF, expr='shy', look='rosie')],
     drape=dict(DRAPE, y1=[4.32, 4.56], t=[1.15, 1.75]), **NI)       # she pulls it up over her mouth, eyes peeking out (shy)
# R "Good answer."
shot(C(173), W(174, 0), dict(QTOP, motion='push', amt=1.5), [mk(QR2, expr='happy', look=None, speaks='R'), mk(QF, expr='dreamy', look=None)],
     drape=dict(DRAPE, y1=[4.56, 4.56]), dust=60, **NI)

# =======================================================================================================
# "I NEED A BOYFRIEND"  lines 205-220 (kitchen, evening)
# =======================================================================================================
HOB = [2.9, 4.15, 0]; RK = [3.75, 3.55, 0]
PANP = [3.042, 4.656, 0.976]; PANR = [0, 0, -77.6]      # in his fist (hand 3.10, 4.40, 1.03), pan bottom 7 cm over the burner
PAN = {'prop': 'PROP_FryingPan', 'pos': PANP, 'rot': PANR}
FK = mk(FINN, pos=HOB, rz=180, pose='hold_pan')
FKT = mk(FINN, pos=HOB, rz=face(HOB, RK), pose='idle')
RKS = mk(ROS_HD, pos=RK, rz=face(RK, HOB), pose='phone_look', hold={'R': 'PROP_Phone'})
# "The next evening, you're making dinner when Rosie walks into the kitchen holding her phone."
n0 = W(174, 0)
shot(W(174, 0), C(175), dict(pos=[4.6, 1.2, 1.7], target=[2.9, 4.2, 1.0], lens=24, fstop=3.5, focus='finn', motion='truck_l'),
     [mk(FK, expr='happy', look=[2.9, 4.62, 0.95]),
      mk(ROS_HD, pos=[5.6, 2.6, 0], rz=90, pose='phone_look', hold={'R': 'PROP_Phone'}, expr='neutral', look=None,
         walk=[[W(174, 7) - n0, C(175) - n0 - 0.2, RK]], walk_turn=face(RK, HOB))], items=[PAN], **NI)
# R "Finn, I need a boyfriend."
shot(C(175), C(176), dict(on='rosie', frame='MCU', az=-20, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(RKS, expr='neutral', look=[3.75, 3.2, 1.0], speaks='R', keys=[[0.7, {'look': 'finn', 'expr': 'smile'}]]), mk(FK, expr='happy', look=[2.9, 4.62, 0.95])], items=[PAN], **NI)
# "You nearly drop the frying pan."
shot(C(176), C(177), dict(on='finn', frame='MS', az=-70, lens=32, fstop=2.2, focus='finn', motion='static', punch=[0.25, 1.2]),
     [mk(FK, expr='shock', look=[2.9, 4.62, 0.95], keys=[[0.2, {'pose': 'hands_up'}]])],
     items=[dict(prop='PROP_FryingPan', pos=PANP, linear=True,
                 path=[[0.0, PANP, PANR], [0.2, PANP, PANR], [0.34, [3.042, 4.656, 0.93], [6, -4, -77.6]], [0.42, [3.042, 4.656, 0.912], PANR],
                       [0.5, [3.042, 4.656, 0.918], [-2, 1, -77.6]], [0.58, [3.042, 4.656, 0.912], PANR]])], **NI)   # slips out of his hand, clatters flat onto the hob
# F "What?"
shot(C(177), C(178), dict(on='finn', frame='CU', az=15, lens=55, fstop=1.6, focus='finn', motion='static', punch=[0.05, 1.2]),
     [mk(FKT, expr='shock', look='rosie', speaks='F'), mk(RKS, expr='smile', look='finn')], items=[PAN], **NI)
# R "For tomorrow night. There's a party, Jace is going, and he's been telling everyone that I'm still obsessed with him."
shot(C(178), W(178, 6), dict(on='rosie', frame='MCU', az=-25, lens=45, fstop=1.8, focus='rosie', motion='truck_r'),
     [mk(RKS, expr='neutral', look='finn', speaks='R', keys=[[0.2, {'pose': 'shrug'}]]), mk(FKT, expr='stunned', look='rosie')], items=[PAN], **NI)
shot(W(178, 6), W(178, 9), dict(on='jace', frame='CU', az=-15, el=-6, lens=50, fstop=1.6, focus='jace', motion='push'),
     [mk(JACE, pos=JL, rz=face(JL, [20.0, 1.2]), pose='arms_crossed', expr='cool', look='cam')], set='college', dust=80)
shot(W(178, 9), C(179), dict(on='rosie', frame='CU', az=-10, lens=55, fstop=1.6, focus='rosie', motion='push'),
     [mk(RKS, expr='annoyed', look='finn', speaks='R', keys=[[1.6, {'expr': 'unimpressed'}]]), mk(FKT, expr='stunned', look='rosie')], **NI)
# F "Oh."
shot(C(179), C(180), dict(on='finn', frame='MCU', az=20, lens=45, fstop=1.8, focus='finn', motion='push'), [mk(FKT, expr='sad', look='rosie', speaks='F'), mk(RKS, expr='unimpressed', look='finn')], items=[PAN], **NI)
# R "So... come with me?"
shot(C(180), C(181), dict(on='rosie', frame='CU', az=-15, lens=55, fstop=1.6, focus='rosie', motion='push'),
     [mk(RKS, pose='hands_back', hold={}, expr='shy', look='finn', speaks='R', keys=[[1.2, {'expr': 'smile'}]]), mk(FKT, expr='sad', look='rosie')], **NI)
# F "As your boyfriend?"
shot(C(181), C(182), dict(on='finn', frame='CU', az=15, lens=55, fstop=1.6, focus='finn', motion='static', punch=[0.1, 1.15]),
     [mk(FKT, expr='flustered', look='rosie', speaks='F'), mk(RKS, pose='hands_back', hold={}, expr='smile', look='finn')], items=[PAN], **NI)
# R "Fake boyfriend."
shot(C(182), C(183), dict(on='rosie', frame='MCU', az=-25, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(RKS, pose='point', hold={}, expr='deadpan', look='finn', speaks='R'), mk(FKT, expr='flustered', look='rosie')], **NI)
# "Of course."
shot(C(183), C(184), dict(on='finn', frame='CU', az=-5, lens=55, fstop=1.6, focus='finn', motion='static'), [mk(FKT, expr='deadpan', look='rosie'), mk(RKS, pose='point', hold={}, expr='deadpan', look='finn')], items=[PAN], **NI)
# R "Unless you'd prefer the real position."
shot(C(184), C(185), dict(on='rosie', frame='CU', az=-12, lens=60, fstop=1.6, focus='rosie', motion='push', amt=1.5),
     [mk(RKS, pose='hands_back', hold={}, expr='tease', look='finn', speaks='R')], **NI)
# F "Fake is fine," you say.
shot(C(185), C(186), dict(on='finn', frame='MCU', az=-20, lens=45, fstop=1.8, focus='finn', motion='push'),
     [mk(FKT, expr='smile', look='rosie', speaks='F', pose='shrug'), mk(RKS, pose='hands_back', hold={}, expr='smile', look='finn')], items=[PAN], **NI)
# "Her smile disappears for half a second."
shot(C(186), C(187), dict(on='rosie', frame='CU', az=-8, lens=60, fstop=1.6, focus='rosie', motion='static'),
     [mk(RKS, pose='hands_back', hold={}, expr='smile', look='finn', keys=[[0.3, {'expr': 'sad'}], [1.7, {'expr': 'smile'}]])], **NI)
# R "Cool. Fake it is."
r1 = C(187)
shot(C(187), C(188), dict(on=['rosie', 'finn'], frame='MS', az=60, lens=30, fstop=2.4, focus='rosie', motion='truck_l'),
     [mk(RKS, pose='hands_back', hold={}, expr='smile', look='finn', speaks='R', walk=[[1.9, 3.2, [5.3, 2.5, 0]]]), mk(FKT, expr='neutral', look='rosie')], items=[PAN], **NI)

# =======================================================================================================
# THE GREEN DRESS  lines 221-231 (living room, the following night)
# =======================================================================================================
ROS_D = dict(id='rosie', model='girl_lead', props={'outfit': 0, 'barefoot': 0, 'dress': 1})
FG = [4.45, 2.6, 0]; RG = [6.35, 1.6, 0]      # Finn beside the coffee table (it stands at 5.3, 2.55), not in it
FGD = mk(FINN, pos=FG, rz=face(FG, RG), pose='idle')
RGD = mk(ROS_D, pos=RG, rz=face(RG, FG), pose='hands_back')
g0 = C(188)
# "The following night, you're waiting in the living room"
shot(C(188), W(188, 9), dict(pos=[3.4, 4.3, 1.6], target=[6.0, 1.5, 1.0], lens=24, fstop=3.5, focus='finn', motion='truck_r'),
     [mk(FGD, rz=face(FG, [7.1, 1.05]), pose='phone_look', hold={'R': 'PROP_Phone'}, expr='neutral', look=[5.3, 2.2, 0.9])], **NI)
# "when Rosie walks out of the bedroom wearing a green dress."
shot(W(188, 9), W(188, 16), dict(on='finn', frame='MCU', az=20, lens=45, fstop=1.8, focus='finn', motion='push'),
     [mk(FGD, rz=face(FG, [7.1, 1.05]), pose='phone_look', hold={'R': 'PROP_Phone'}, expr='neutral', look=[5.3, 2.2, 0.9],
         keys=[[0.6, {'look': [7.1, 1.1, 1.3], 'expr': 'surprised'}]])], **NI)
w1 = W(188, 16)
shot(W(188, 16), C(189), dict(pos=[4.9, 2.95, 1.25], target=[6.9, 1.15, 1.0], lens=30, fstop=2.4, focus='rosie', motion='crane_up', amt=1.5),   # from the living room toward the bedroom door
     [mk(ROS_D, pos=[7.6, 0.95, 0], rz=-90, pose='hands_back', expr='shy', look=None, walk=[[0.0, 0.55, [6.75, 0.95, 0]], [0.55, 1.1, RG]], walk_turn=face(RG, FG))],
     set_rot={'Door_Bed_Hinge': 75}, dust=110, **NI)
# R "Well?"
shot(C(189), C(190), dict(on='rosie', frame='MCU', az=-15, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(RGD, pose='shrug', expr='smile', look='finn', speaks='R')], **NI)
# "You forget every adjective you've ever learned."
shot(C(190), C(191), dict(on='finn', frame='CU', az=12, lens=55, fstop=1.6, focus='finn', motion='static', punch=[0.4, 1.15]),
     [mk(FGD, expr='stunned', look='rosie', keys=[[0.6, {'expr': 'blank'}]]), mk(RGD, expr='smile', look='finn')], **NI)
# F "Green."
shot(C(191), C(192), dict(on='finn', frame='CU', az=-10, lens=60, fstop=1.6, focus='finn', motion='static', punch=[0.05, 1.2]),
     [mk(FGD, expr='blank', look='rosie', speaks='F')], **NI)
# "She looks down at herself."
shot(C(192), C(193), dict(on='rosie', frame='MS', az=-20, lens=38, fstop=2.0, focus='rosie', motion='push'),
     [mk(RGD, pose='idle', expr='curious', look='finn', keys=[[0.3, {'look': [6.3, 1.45, 0.4]}]]), mk(FGD, expr='blank', look='rosie')], **NI)
# R "Excellent observation, Finn."
shot(C(193), C(194), dict(on='rosie', frame='MCU', az=15, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(RGD, pose='arms_crossed', expr='unimpressed', look='finn', speaks='R', keys=[[1.2, {'expr': 'tease'}]])], **NI)
# F "I mean, you look beautiful."
shot(C(194), C(195), dict(on='finn', frame='MCU', az=-25, lens=45, fstop=1.8, focus='finn', motion='push', amt=1.4),
     [mk(FGD, expr='flustered', look='rosie', speaks='F', keys=[[0.9, {'expr': 'blush'}]]), mk(RGD, pose='arms_crossed', expr='tease', look='finn')], dust=80, **NI)
# R "Thanks."
shot(C(195), C(196), dict(on='rosie', frame='MCU', az=20, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(RGD, pose='hands_back', expr='shy', look=[7.2, 2.6, 1.2], speaks='R'), mk(FGD, expr='blush', look='rosie')], **NI)
# "And that's the first time you've ever seen Rosie blush."
shot(C(196), W(196, 7), dict(on='rosie', frame='CU', az=8, lens=60, fstop=1.6, focus='rosie', motion='push', amt=1.8),
     [mk(RGD, pose='hands_back', expr='blush', look=[7.2, 2.6, 1.2])], dust=90, **NI)
shot(W(196, 7), C(197), dict(pos=[6.3, 4.1, 1.55], target=[5.4, 2.1, 1.05], lens=28, fstop=2.8, focus='rosie', motion='pull', amt=1.3),   # both, from the kitchen side
     [mk(RGD, pose='hands_back', expr='blush', look='finn'), mk(FGD, expr='dreamy', look='rosie')], dust=90, **NI)

# ---- lines 232-515: the party -> walk home -> flashlight -> class -> classmate -> storm -> last night -> moving day
#      -> parking lot -> the dream.  exec'd by shots.py (uses C / W / face / mk / nshot and the cast from shots_rest_a.py)

def dance(dur, a='dance_a', b='dance_b', step=0.45, t0=0.0):
    k, t, out = 0, t0, []
    while t < dur:
        out.append([round(t, 2), {'pose': a if k % 2 == 0 else b}]); t += step; k += 1
    return out

# =======================================================================================================
# THE PARTY (college set, "Party" stage, night)  lines 232-258
# =======================================================================================================
PDF = [31.75, 0.9, 0]; PDR = [32.25, 0.9, 0]
DOOR_F = mk(FINN, pos=PDF, rz=180, pose='idle')
DOOR_R = mk(ROS_D, pos=PDR, rz=180, pose='idle')
EXTRAS = lambda dur: [mk(MIA, pos=[35.4, 4.2, 0], rz=20, pose='dance_a', expr='happy', look=None, keys=dance(dur)),
                      mk(MAX, pos=[37.0, 5.0, 0], rz=-30, pose='dance_b', expr='bigsmile', look=None, keys=dance(dur, step=0.5)),
                      mk(KAI, pos=[38.3, 3.9, 0], rz=10, pose='dance_a', expr='happy', look=None, keys=dance(dur, step=0.55), wear=['PROP_Acc_Headphones'])]
PWIDE = dict(pos=[35.6, 4.0, 1.75], target=[32.0, 0.9, 1.1], lens=26, fstop=3.0, focus='rosie')
# "At the party, she grabs your hand before you even walk through the door."
d = C(198) - C(197)
shot(C(197), C(198), dict(PWIDE, motion='push'),
     [mk(DOOR_F, expr='nervous', look=None), mk(DOOR_R, expr='smile', look='finn', keys=[[W(197, 4) - C(197), {'pose': 'hold_hand'}]])] + EXTRAS(d), dust=60, **CON)
HF = mk(DOOR_F, pose='hold_hand'); HR = mk(DOOR_R, pose='hold_hand')
# R "Remember, we're dating."
shot(C(198), C(199), dict(on='rosie', frame='MCU', az=-25, lens=45, fstop=1.8, focus='rosie', motion='push'), [mk(HR, expr='tease', look='finn', speaks='R'), mk(HF, expr='nervous', look='rosie')], **CON)
# F "Right."
shot(C(199), C(200), dict(on='finn', frame='MCU', az=25, lens=45, fstop=1.8, focus='finn', motion='static', punch=[0.1, 1.12]), [mk(HF, expr='nervous', look='rosie', speaks='F'), mk(HR, expr='tease', look='finn')], **CON)
# "She introduces you to her friends,"
GF = [33.4, 3.2, 0]; GR = [33.9, 3.3, 0]
# "rests her head on your shoulder,"
SF = [31.72, 6.2, 0.42]; SR = [31.72, 6.62, 0.42]
# "and pulls you onto the dance floor,"
p0 = C(200)
# "even though your dancing looks like someone trying to escape a spiderweb."
DF = [35.7, 4.5, 0]; DR = [36.3, 4.5, 0]
dd = C(200) - C(200)
# "Then Jace shows up."
SBF = [35.75, 4.45, 0]; SBR = [36.2, 4.45, 0]; JP = [36.0, 2.9, 0]
FS = mk(FINN, pos=SBF, rz=0, pose='hold_hand'); RS = mk(ROS_D, pos=SBR, rz=0, pose='hold_hand')
JS = mk(JACE, pos=JP, rz=face(JP, [36.0, 4.45]), pose='arms_crossed')
shot(C(200), C(201), dict(on='jace', frame='MS', az=0, el=-12, lens=30, fstop=2.2, focus='jace', motion='crane_up', amt=1.5, punch=[0.3, 1.12]),
     [mk(JACE, pos=[33.0, 1.2, 0], rz=-60, pose='relaxed', expr='cool', look=None, walk=[[0.0, 1.4, JP]], walk_turn=face(JP, [36.0, 4.45]))], dust=90, **CON)
# J "Seriously? You two?"
shot(C(201), C(202), dict(on='jace', frame='MCU', az=20, lens=45, fstop=1.8, focus='jace', motion='static'), [mk(JS, expr='smirk', look='finn', speaks='J'), mk(FS, expr='nervous', look='jace'), mk(RS, expr='neutral', look='jace')], **CON)
# "Rosie moves closer to you."
RCL = [36.12, 4.17, 0]     # 'moves closer': a step forward to his side, head 0.46 m from his (0.30 m side by side made the heads intersect)
shot(C(202), C(203), dict(on=['finn', 'rosie'], frame='MS', az=0, lens=32, fstop=2.2, focus='rosie', motion='push'),
     [mk(FS, expr='nervous', look='jace'), mk(RS, expr='smirk', look='jace', keys=[[0.2, {'pos': RCL, 'ease': 8}]])], **CON)
RS2 = mk(RS, pos=RCL)
# R "Seriously."
shot(C(203), C(204), dict(on='rosie', frame='CU', az=15, lens=55, fstop=1.6, focus='rosie', motion='push'), [mk(RS2, expr='smirk', look='jace', speaks='R'), mk(FS, expr='nervous', look='jace')], **CON)
# J "Come on, Rosie. You don't have to pretend just to make me jealous."
shot(C(204), C(205), dict(on='jace', frame='MCU', az=-25, lens=45, fstop=1.8, focus='jace', motion='push'), [mk(JS, expr='cool', look='rosie', speaks='J', pose='shrug'), mk(RS2, expr='neutral', look='jace')], **CON)
# R "Who says I'm pretending?"
shot(C(205), C(206), dict(on='rosie', frame='CU', az=10, lens=55, fstop=1.6, focus='rosie', motion='push', amt=1.4), [mk(RS2, expr='smirk', look='jace', speaks='R'), mk(FS, expr='shock', look='rosie')], **CON)
# "Then she turns toward you, wraps her arms around your neck, and leans close."
NF = [35.8, 4.42, 0]; NR = [36.26, 4.42, 0]      # 0.46 apart: torsos (0.18 + 0.17) nearly touch, the ~0.41 m heads stay clear
HUGF = mk(FINN, pos=NF, rz=face(NF, NR), pose='idle', tilt=18); HUGR = mk(ROS_D, pos=NR, rz=face(NR, NF), pose='arms_neck', tilt=18)   # heads tilted to their own right: apart
shot(C(206), C(207), dict(on=['finn', 'rosie'], frame='MS', az=0, lens=32, fstop=2.0, focus='rosie', motion='push', amt=1.3),
     [mk(FS, expr='shock', look='rosie', tilt=18, keys=[[0.6, {'rz': face(NF, NR), 'pos': NF}]]),
      mk(RS2, expr='smirk', look='finn', tilt=18, keys=[[0.4, {'rz': face(NR, NF), 'pos': NR}], [W(206, 5) - C(206), {'pose': 'arms_neck', 'expr': 'tease'}]])], dust=80, **CON)
# R "Relax, boyfriend."
shot(C(207), C(208), dict(on='rosie', frame='CU', az=-35, lens=55, fstop=1.6, focus='rosie', motion='push'), [mk(HUGR, expr='tease', look='finn', speaks='R'), mk(HUGF, expr='flustered', look='rosie')], **CON)
# "You put your hands around her waist."
shot(C(208), C(209), dict(on='finn', frame='MS', az=35, lens=35, fstop=2.0, focus='finn', motion='push'), [mk(HUGF, expr='flustered', look='rosie', keys=[[0.4, {'pose': 'hands_waist'}]]), mk(HUGR, expr='tease', look='finn')], **CON)
HUGF2 = mk(HUGF, pose='hands_waist')
# "She's looking at your lips."
shot(C(209), C(210), dict(on='rosie', frame='CU', az=-30, lens=60, fstop=1.6, focus='rosie', motion='push', amt=1.4), [mk(HUGR, expr='dreamy', look='finn'), mk(HUGF2, expr='blush', look='rosie')], dust=100, **CON)
# "You're looking at hers."
shot(C(210), C(211), dict(on='finn', frame='CU', az=30, lens=60, fstop=1.6, focus='finn', motion='push', amt=1.4), [mk(HUGF2, expr='blush', look='rosie'), mk(HUGR, expr='dreamy', look='finn')], dust=100, **CON)
# "And just when you're absolutely certain she's about to kiss you,"
shot(C(211), W(211, 11), dict(on=['finn', 'rosie'], frame='MCU', az=0, lens=40, fstop=1.6, focus='rosie', motion='push', amt=2.0),
     [mk(HUGF2, expr='closed', look='rosie'), mk(HUGR, expr='closed', look='finn', keys=[[0.5, {'pos': NR, 'ease': 30}]])], dust=120, **CON)
# "Jace walks away."
shot(W(211, 11), C(212), dict(pos=[36.0, 5.6, 1.5], target=[35.5, 2.0, 1.2], lens=30, fstop=2.4, focus='jace', motion='static'),
     [mk(JS, expr='annoyed', look=None, walk=[[0.0, 1.6, [33.0, 1.0, 0]]]), mk(HUGF2, expr='closed', look='rosie'), mk(HUGR, pos=NR, expr='closed', look='finn')], **CON)
# "Rosie notices."
shot(C(212), C(213), dict(on='rosie', frame='CU', az=-20, lens=55, fstop=1.6, focus='rosie', motion='static'),
     [mk(HUGR, pos=NR, expr='closed', look='finn', keys=[[0.3, {'expr': 'neutral', 'look': [33.5, 1.2, 1.4]}]]), mk(HUGF2, expr='closed', look='rosie')], **CON)
# R "Well, that worked."
shot(C(213), C(214), dict(on='rosie', frame='MCU', az=-30, lens=45, fstop=1.8, focus='rosie', motion='push'), [mk(HUGR, pos=NR, expr='smile', look='finn', speaks='R'), mk(HUGF2, expr='blank', look='rosie')], **CON)
# "She smiles and lets go."
shot(C(214), C(215), dict(on=['finn', 'rosie'], frame='MS', az=0, lens=32, fstop=2.2, focus='finn', motion='truck_r'),
     [mk(HUGF2, expr='blank', look='rosie', keys=[[0.5, {'pose': 'idle'}]]), mk(HUGR, pos=NR, expr='happy', look='finn', keys=[[0.3, {'pose': 'idle', 'pos': NR}]])], **CON)
# "You suddenly hate Jace for leaving."
shot(C(215), C(216), dict(on='finn', frame='CU', az=15, lens=55, fstop=1.6, focus='finn', motion='static', punch=[0.3, 1.25], roll=-6),
     [mk(HUGF, expr='angry', look=[33.5, 1.2, 1.4])], **CON)

# =======================================================================================================
# THE WALK HOME (college set, night street)  lines 259-271
# =======================================================================================================
def walkpair(t0, t1, x0, f_expr='nervous', r_expr='smile', f_keys=(), r_keys=(), f_speak=None, r_speak=None, f_pose='idle', r_pose='relaxed'):
    d_ = t1 - t0; dx = 1.1 * d_
    f = mk(FINN, pos=[x0, 3.15, 0.12], rz=90, pose=f_pose, expr=f_expr, look='rosie', walk=[[0.0, d_, [x0 + dx, 3.15, 0.12]]], keys=list(f_keys))
    r = mk(ROS_D, pos=[x0, 3.65, 0.12], rz=90, pose=r_pose, expr=r_expr, look='finn', walk=[[0.0, d_, [x0 + dx, 3.65, 0.12]]], keys=list(r_keys))
    if f_speak: f['speaks'] = 'F'
    if r_speak: r['speaks'] = 'R'
    return [f, r]
WX = [62.0]
def wx(t0, t1):
    x = WX[0]; WX[0] += 1.1 * (t1 - t0); return x

# =======================================================================================================
# MR. FLASHLIGHT (bed, night)  lines 272-295
# =======================================================================================================
FF = mk(FINN_N, pos=[8.9, 3.3, LY], rz=0, rx=-90, pose='lie_stiff')
FR = mk(ROS_HD, pos=[9.45, 3.3, LY], rz=0, rx=-90, pose='lie')
FFC = dict(pos=[8.92, 3.95, 1.95], target=[8.92, 4.6, 0.8], lens=30, fstop=1.8, focus='finn')
FRC = dict(pos=[9.45, 3.95, 1.95], target=[9.45, 4.6, 0.8], lens=30, fstop=1.8, focus='rosie')
FTOP = dict(pos=[9.18, 3.15, 2.55], target=[9.18, 4.15, 0.6], lens=24, fstop=4.0)
# "Rosie keeps moving around, trying to get comfortable, until she finally settles beside you."
r0 = C(241)
FR = mk(FR, pos=[9.38, 3.3, LY])
FRC = dict(FRC, pos=[9.38, 3.95, 1.95], target=[9.38, 4.6, 0.8])
FFL = mk(FF, pose='phone_look', hold={'R': 'PROP_Flashlight'})
FR2 = mk(FR, rz=-10)
# "You turn away and pull your pillow over your face."
PFACE = {'prop': 'PROP_Pillow', 'pos': [8.92, 4.62, 0.98], 'rot': [90, 0, 0]}

# =======================================================================================================
# IN CLASS: the flashlight emoji  lines 296-298 (college classroom, day)
# =======================================================================================================
CLF = [49.68, 1.05, 0.45]
CLS = mk(FINN, pos=CLF, rz=180, legs='sit', pose='phone_look', hold={'R': 'PROP_Phone'})
CLX = [mk(KAI, pos=[47.28, 1.05, 0.45], rz=180, legs='sit', pose='eat', expr='neutral', look=[47.6, 1.6, 0.8]),
       mk(MIA, pos=[52.08, 2.65, 0.45], rz=180, legs='sit', pose='eat', expr='neutral', look=[52.4, 3.2, 0.8])]
PHD = [49.75, 1.45, 0.765]

# =======================================================================================================
# THE CLASSMATE  lines 299-331 (apartment, afternoon: island stools, then the couch)
# =======================================================================================================
ST_F = [1.5, 2.23, 0.66]; ST_M = [2.5, 2.23, 0.66]
SF_ = mk(FINN, pos=ST_F, rz=180, legs='sit', pose='hands_lap')
SM_ = mk(MIA, pos=ST_M, rz=180, legs='sit', pose='hands_lap')
MUGS = [{'prop': 'PROP_Mug_OkayestArtist', 'pos': [1.55, 2.6, 0.9], 'rz': 150}, {'prop': 'PROP_Mug_OkayestArtist', 'pos': [2.45, 2.62, 0.9], 'rz': 210}]
SKB = {'prop': 'PROP_Sketchbook_Open', 'pos': [2.0, 2.72, 0.9], 'rz': 180}
KIT = MUGS + [SKB]
RIN = [2.0, 1.55, 0]
RJ = mk(ROS_J, pos=RIN, rz=face(RIN, [2.0, 2.3]), pose='relaxed')
HK = dict(items=KIT, hide=['K_CerealBowl', 'K_CerealBox', 'K_Milk'])
# "Rosie smiles, sits beside you, and rests her head on your shoulder."
RB = [1.05, 2.0, 0]
RLEAN = mk(ROS_J, pos=RB, rz=face(RB, [1.5, 2.6]), pose='hug_self')
# couch: "After your classmate leaves, you turn toward her."
CF_ = mk(FINN, mark='Liv_Sofa_R', legs='sit', pose='hands_lap')
CR_ = mk(ROS_J, mark='Liv_Sofa_L', legs='sit', pose='hands_lap')
CUSH = {'prop': 'PROP_Pillow', 'pos': [4.75, 1.45, 0.75], 'rot': [90, 0, 180], 'scale': 0.7}
COUCH = dict(pos=[5.3, 3.2, 1.25], target=[5.3, 1.3, 0.85], lens=30, fstop=2.2, focus='finn')
FST = mk(FINN, pos=[5.3, 2.0, 0], rz=face([5.3, 2.0], [4.75, 1.3]), pose='idle')
CF2 = mk(CF_, expr='smirk')

# =======================================================================================================
# MR. FLASHLIGHT  lines 211-235 (bed, night): one shared blanket, heads out. She settles on her side with her back
# against him, he lies on his side behind her (both facing +X): the "poking". Later she rolls to face him, he rolls onto
# his back, she shifts close to his ear, he pulls a pillow over his face. No real flashlight: it is not a flashlight.
# =======================================================================================================
SIDE_Z = 0.80                                              # body axis on the mattress when lying on a side
SIDE_TILT = 30                                              # head roll so it rests on the pillow (measured below)
FB = mk(FINN_N, pos=[8.95, 3.3, LY], rz=0, rx=-90, pose='lie')                     # Finn on his back
RB = mk(ROS_HD, pos=[9.5, 3.3, LY], rz=0, rx=-90, pose='lie')                      # Rosie on her back
FSP = mk(FINN_N, pos=[8.98, 3.3, SIDE_Z], rz=0, rx=-90, ry=90, pose='hug_book', legs='knees_low', tilt=SIDE_TILT)   # on his side, facing +X (behind her)
RSP = mk(ROS_HD, pos=[9.42, 3.25, SIDE_Z], rz=0, rx=-90, ry=90, pose='hug_book', legs='knees_low', tilt=SIDE_TILT)  # on her side, facing +X, back against him
RFC = mk(RSP, ry=-90, tilt=-SIDE_TILT)                                            # rolled over, facing him (-X)
RLN = mk(RFC, pos=[9.37, 3.3, SIDE_Z])                                            # shifted close to his ear
BLK = dict(x=[8.42, 10.28], y0=2.75, y1=[4.32, 4.32], mat='M_purple.001')        # the shared blanket (heads out)
RPIL = {'prop': 'PROP_Pillow', 'pos': [9.40, 4.72, 0.55], 'rot': [0, 0, 90]}       # her pillow, under her head
BLKM = dict(BLK, every=0.3)                                                       # ... re-laid while someone moves under it
FTOP = dict(pos=[9.18, 3.65, 2.55], target=[9.18, 4.45, 0.7], lens=24, fstop=4.0)
FFC = dict(pos=[8.95, 4.2, 1.95], target=[8.95, 4.62, 0.8], lens=30, fstop=1.8, focus='finn')       # Finn on his back, from above
CAM_RS = dict(pos=[10.1, 4.6, 1.0], target=[9.42, 4.58, 0.88], lens=32, fstop=1.8, focus='rosie', roll=-90)      # face level, in front of her (she faces +X)  # her face while she faces +X
CAM_FS = dict(pos=[9.85, 4.62, 1.75], target=[8.98, 4.6, 0.88], lens=32, fstop=1.8, focus='finn', roll=-90)    # over her head, at his face   # his face behind her, from above
CAM_RF = dict(pos=[8.55, 4.6, 1.75], target=[9.42, 4.58, 0.88], lens=32, fstop=1.8, focus='rosie', roll=90)     # over his head, at her face (she faces him)   # her face while she faces him
CAM_FF = dict(pos=[9.85, 4.62, 1.75], target=[8.98, 4.6, 0.88], lens=32, fstop=1.8, focus='finn', roll=-90)    # over her head, at his face   # his face while he faces her
# "That night, you're both lying in bed under the same blanket."
shot(C(216), C(217), dict(FTOP, motion='push', amt=1.2), [mk(FB, expr='nervous', look=None), mk(RB, expr='smile', look=None)], drape=BLK, hide=['B_Pillow1'], **NI)
# "Rosie keeps moving around, trying to get comfortable, until she finally settles right against you."
shot(C(217), C(218), dict(FTOP, pos=[9.18, 3.3, 2.4], motion='static'),
     [mk(FB, expr='nervous', look=None, keys=[[2.5, {'ry': 90, 'pos': FSP['pos'], 'pose': 'hug_book', 'legs': 'knees_low', 'ease': 10}], [4.0, {'expr': 'shock'}]]),
      mk(RB, expr='annoyed', look=None, keys=[[0.4, {'rz': 8, 'ease': 6}], [1.2, {'rz': -8, 'ease': 6}],
                                              [2.0, {'rz': 0, 'ry': 90, 'pos': [9.56, 3.25, SIDE_Z], 'pose': 'hug_book', 'legs': 'knees_low', 'ease': 10}],
                                              [3.4, {'pos': RSP['pos'], 'ease': 12, 'expr': 'closed'}]])], drape=BLKM, hide=['B_Pillow1'], **NI)
# "Then she pauses."
shot(C(218), C(219), dict(CAM_RS, motion='static'), [mk(RSP, expr='closed', look=None, keys=[[0.5, {'expr': 'curious'}]]), mk(FSP, expr='shock', look=None)], drape=BLK, hide=['B_Pillow1'], **NI)
# R "Finn?"  F "Yeah?"
shot(C(219), C(220), dict(CAM_RS, motion='push'), [mk(RSP, expr='curious', look=None, speaks='R'), mk(FSP, expr='shock', look=None)], drape=BLK, hide=['B_Pillow1'], **NI)
shot(C(220), C(221), dict(CAM_RS, motion='push'), [mk(RSP, expr='curious', look=None), mk(FSP, expr='nervous', look=None)], drape=BLK, hide=['B_Pillow1'], **NI)   # his answer off-screen, on her face
# R "Something's poking me."
shot(C(221), C(222), dict(CAM_RS, lens=40, motion='push'), [mk(RSP, expr='curious', look=None, speaks='R', keys=[[0.8, {'expr': 'smirk'}]]), mk(FSP, expr='nervous', look=None)], drape=BLK, hide=['B_Pillow1'], **NI)
# "You freeze."
shot(C(222), C(223), dict(FTOP, pos=[9.2, 3.95, 2.1], target=[9.2, 4.5, 0.8], lens=30, motion='static', punch=[0.05, 1.2]), [mk(FSP, expr='shock', look=None), mk(RSP, expr='smirk', look=None)], drape=BLK, hide=['B_Pillow1'], **NI)
# F "Oh. That's, uh... my flashlight."
shot(C(223), W(223, 3), dict(CAM_RS, motion='push'), [mk(RSP, expr='smirk', look=None), mk(FSP, expr='flustered', look=None)], drape=BLK, hide=['B_Pillow1'], **NI)
shot(W(223, 3), C(224), dict(FTOP, pos=[9.18, 3.4, 2.2], target=[9.18, 4.1, 0.8], lens=30, motion='push'),
     [mk(FSP, expr='flustered', look=None, keys=[[0.15, {'ry': 0, 'pos': FB['pos'], 'pose': 'lie', 'legs': 'stand', 'tilt': 0, 'ease': 12}]]), mk(RSP, expr='tease', look=None)], drape=BLKM, hide=['B_Pillow1'], **NI)
# "She slowly turns toward you."
shot(C(224), C(225), dict(FTOP, pos=[9.18, 3.45, 2.1], target=[9.18, 4.3, 0.8], lens=30, motion='push', amt=1.3),
     [mk(RSP, expr='tease', look=None, keys=[[0.3, {'ry': -90, 'ease': 22}], [1.2, {'look': 'finn'}]]), mk(FB, expr='flustered', look=None)], drape=BLKM, hide=['B_Pillow1'], **NI)
# R "Your flashlight?"
shot(C(225), C(226), dict(CAM_RF, motion='static'), [mk(RFC, expr='tease', look='finn', speaks='R'), mk(FB, expr='nervous', look=None)], drape=BLK, hide=['B_Pillow1'], **NI)
# F "For emergencies."
shot(C(226), C(227), dict(FFC, motion='static', punch=[0.2, 1.12]), [mk(FB, expr='nervous', look='rosie', speaks='F'), mk(RFC, expr='tease', look='finn')], drape=BLK, hide=['B_Pillow1'], **NI)
# R "Mm-hm. Must be a pretty big emergency."
shot(C(227), C(228), dict(CAM_RF, lens=40, motion='push', amt=1.3), [mk(RFC, expr='tease', look='finn', speaks='R', keys=[[1.6, {'expr': 'wink'}]]), mk(FB, expr='nervous', look='rosie')], dust=60, drape=BLK, hide=['B_Pillow1'], **NI)
# "You stare at the ceiling and pray for death."   (he rolls onto his back)
shot(C(228), C(229), dict(FFC, lens=36, motion='static', roll=6),
     [mk(FB, expr='blank', look=None, keys=[[1.4, {'expr': 'annoyed'}]]),
      mk(RFC, expr='wink', look='finn')], drape=BLKM, hide=['B_Pillow1'], **NI)
# "She bites her lip, trying very hard not to laugh."
shot(C(229), C(230), dict(CAM_RF, lens=38, motion='push', amt=1.3), [mk(RFC, expr='giggle', look='finn'), mk(FB, expr='annoyed', look=None)], drape=BLK, hide=['B_Pillow1'], **NI)
# R "You know, most people keep their flashlight in a drawer, Finn."
shot(C(230), W(230, 6), dict(CAM_RF, motion='truck_l'), [mk(RFC, expr='tease', look='finn', speaks='R'), mk(FB, expr='annoyed', look=None)], drape=BLK, hide=['B_Pillow1'], **NI)
shot(W(230, 6), C(231), dict(FTOP, motion='push'), [mk(RFC, expr='cat', look='finn', speaks='R'), mk(FB, expr='flustered', look=None)], drape=BLK, hide=['B_Pillow1'], **NI)
# F "Can we please go to sleep?"
shot(C(231), C(232), dict(FFC, motion='push'), [mk(FB, expr='annoyed', look=None, speaks='F'), mk(RFC, expr='cat', look='finn')], drape=BLK, hide=['B_Pillow1'], **NI)
# "She leans in close, right next to your ear."
shot(C(232), C(233), dict(FTOP, pos=[9.1, 3.45, 2.1], target=[9.1, 4.35, 0.8], lens=32, motion='push', amt=1.3),
     [mk(RFC, expr='smirk', look='finn', keys=[[0.3, {'pos': RLN['pos'], 'ease': 18}]]), mk(FB, expr='nervous', look=None)], dust=80, drape=BLKM, hide=['B_Pillow1'], **NI)
# R "Relax. I'm just saying... it's a very impressive flashlight."
shot(C(233), W(233, 2), dict(FFC, pos=[9.05, 3.95, 1.9], target=[9.1, 4.6, 0.8], lens=32, motion='push'), [mk(RLN, expr='tease', look='finn', speaks='R'), mk(FB, expr='flustered', look=None)], drape=BLK, hide=['B_Pillow1'], **NI)
shot(W(233, 2), C(234), dict(CAM_RF, lens=40, motion='push', amt=1.4),
     [mk(RLN, expr='smirk', look='finn', speaks='R', keys=[[2.4, {'expr': 'wink'}]]), mk(FB, expr='flustered', look=None)], dust=100, drape=BLK, hide=['B_Pillow1'], **NI)
# "You pull your pillow over your face."  (no pillow: he hides his face in both hands; the line stays as recorded)
FBH = mk(FB, pose='hands_face')
shot(C(234), C(235), dict(FFC, motion='static'), [mk(FB, expr='flustered', look=None, keys=[[0.25, {'pose': 'hands_face'}], [0.6, {'expr': 'closed'}]]), mk(RLN, expr='wink', look='finn')],
     drape=BLKM, hide=['B_Pillow1'], **NI)
# "She bursts out laughing."
shot(C(235), C(236), dict(FTOP, motion='static', punch=[0.15, 1.15]), [mk(RLN, expr='laugh', look=None), mk(FBH, expr='closed', look=None)], drape=BLK, hide=['B_Pillow1'], **NI)
# R "Goodnight, Mr. Flashlight."
shot(C(236), C(237), dict(CAM_RF, motion='push'), [mk(RLN, expr='laugh', look='finn', speaks='R', keys=[[1.6, {'expr': 'tease'}]]), mk(FBH, expr='closed', look=None)], drape=BLK, hide=['B_Pillow1'], **NI)
# "Five seconds later, she whispers."
shot(C(237), C(238), dict(FTOP, motion='push'), [mk(FBH, expr='closed', look=None), mk(RLN, expr='smirk', look='finn')], drape=BLK, hide=['B_Pillow1'], **NI)
# R "Should I turn the lights off, or do you have that covered?"
shot(C(238), C(239), dict(CAM_RF, lens=38, motion='push'), [mk(RLN, expr='tease', look='finn', speaks='R', keys=[[3.0, {'expr': 'cat'}]]), mk(FBH, expr='closed', look=None)], drape=BLK, hide=['B_Pillow1'], **NI)
# F "ROSIE!"   (hands come off his face)
shot(C(239), C(240), dict(FTOP, pos=[9.18, 3.3, 2.4], motion='static', shake=5, punch=[0.05, 1.2]),
     [mk(FBH, expr='angry', look='rosie', speaks='F', keys=[[0.12, {'pose': 'lie'}]]), mk(RLN, expr='laugh', look='finn')], drape=BLKM, hide=['B_Pillow1'], **NI)
# "She's still laughing when you finally fall asleep."
shot(C(240), C(241), dict(FTOP, motion='pull', amt=1.6), [mk(FB, expr='closed', look=None), mk(RLN, expr='laugh', look='finn', keys=[[1.5, {'expr': 'smile'}]])],
     dust=40, drape=BLK, hide=['B_Pillow1'], **NI)

# THE STORM  lines 332-388 (living room floor, candles, night)
# =======================================================================================================
SFP = [4.95, 2.0, 0.02]; SRP = [5.65, 2.0, 0.02]
SFL = mk(FINN, pos=SFP, rz=180, legs='sit_cross', pose='hands_lap')
SRL = mk(ROS_HD, pos=SRP, rz=180, legs='sit_cross', pose='hands_lap')
CANDLES = [{'prop': 'PROP_Candle', 'pos': [5.05, 2.6, 0.39]}, {'prop': 'PROP_Candle', 'pos': [5.55, 2.5, 0.39]}, {'prop': 'PROP_Candle', 'pos': [5.3, 2.75, 0.39]}]
SC2 = dict(pos=[5.3, 3.55, 1.0], target=[5.3, 2.0, 0.7], lens=30, fstop=2.0, focus='finn')
SN = dict(light='night', items=CANDLES, dust=50)
# "That Friday night, a massive storm hits."
shot(C(241), C(242), dict(pos=[5.4, 3.6, 1.6], target=[5.4, 5.2, 1.6], lens=28, fstop=2.8, motion='push', shake=4, punch=[1.2, 1.1]), [], light='night')
# "So you light a couple of candles and play truth or dare."
shot(C(242), C(243), dict(pos=[5.3, 2.95, 0.65], target=[5.3, 2.6, 0.45], lens=35, fstop=1.8, motion='push', amt=1.4), [], **SN)
# "Something feels different now."
shot(C(243), C(244), dict(pos=[5.3, 4.0, 1.4], target=[5.3, 2.0, 0.6], lens=28, fstop=2.4, focus='finn', motion='pull'), [mk(SFL, expr='sad', look='rosie'), mk(SRL, expr='sad', look=None, pose='arms_crossed')], **SN)
# "You ask her to tell you something she's never told anyone."
shot(C(244), C(245), dict(on='finn', frame='MCU', az=20, lens=45, fstop=1.8, focus='finn', motion='push'), [mk(SFL, expr='curious', look='rosie'), mk(SRL, expr='sad', look=None)], **SN)
# "She looks down at her hands."
shot(C(245), C(246), dict(on='rosie', frame='CU', az=-10, el=-8, lens=55, fstop=1.6, focus='rosie', motion='push'), [mk(SRL, expr='sad', look=[5.6, 2.3, 0.3])], **SN)
# R "I'm kind of scared of going back to my apartment."
shot(C(246), C(247), dict(on='rosie', frame='MCU', az=-20, lens=45, fstop=1.8, focus='rosie', motion='push'), [mk(SRL, expr='sad', look=[5.6, 2.3, 0.3], speaks='R')], **SN)
# R "Because it's always empty. I come home, nobody's there. Sometimes I leave the TV on just so it feels like somebody's with me."
shot(C(247), W(247, 4), dict(on='rosie', frame='MCU', az=-25, lens=45, fstop=1.8, focus='rosie', motion='push'), [mk(SRL, expr='sad', look=[5.6, 2.3, 0.3], speaks='R')], **SN)
shot(W(247, 4), W(247, 9), dict(SC2, focus='rosie', motion='truck_r'), [mk(SFL, expr='sad', look='rosie'), mk(SRL, expr='sad', look=None, speaks='R', pose='hug_self')], **SN)
shot(W(247, 9), C(248), dict(on='rosie', frame='CU', az=-10, lens=60, fstop=1.6, focus='rosie', motion='push', amt=1.5), [mk(SRL, expr='cry', look=[5.6, 2.3, 0.3], speaks='R', pose='hug_self')], dust=80, light='night', items=CANDLES)
# "You don't know what to say."
shot(C(248), C(249), dict(on='finn', frame='CU', az=15, lens=55, fstop=1.6, focus='finn', motion='push'), [mk(SFL, expr='sad', look='rosie')], **SN)
# R "I like coming home here," she continues. "Even when you're being annoying."
shot(C(249), C(252), dict(on='rosie', frame='MCU', az=-20, lens=45, fstop=1.8, focus='rosie', motion='push'), [mk(SRL, expr='smile', look='finn', speaks='R', pose='hug_self', keys=[[2.6, {'expr': 'tease'}]])], **SN)
# F "You can stay longer if you want."
shot(C(252), C(253), dict(on='finn', frame='MCU', az=20, lens=45, fstop=1.8, focus='finn', motion='push'), [mk(SFL, expr='smile', look='rosie', speaks='F'), mk(SRL, expr='tease', look='finn')], **SN)
# "She smiles."  R "Careful. I might."
shot(C(253), C(255), dict(on='rosie', frame='CU', az=-15, lens=55, fstop=1.6, focus='rosie', motion='push'), [mk(SRL, expr='surprised', look='finn', keys=[[0.3, {'expr': 'smile'}], [C(254) - C(253), {'expr': 'tease'}]], speaks='R')], **SN)
# "She moves closer and rests her head against your chest."
LEAN = [5.22, 2.0, 0.02]
shot(C(255), C(256), dict(SC2, motion='push', amt=1.3), [mk(SFL, expr='surprised', look='rosie'), mk(SRL, expr='closed', look='finn', keys=[[0.3, {'pos': LEAN, 'rz': 150, 'ease': 18}]])], **SN)
SRL2 = mk(SRL, pos=LEAN, rz=150)
# "You put your arm around her."
shot(C(256), C(257), dict(on='finn', frame='MS', az=25, lens=35, fstop=2.0, focus='finn', motion='push'), [mk(SFL, expr='blush', look='rosie', keys=[[0.3, {'pose': 'pat'}]]), mk(SRL2, expr='closed', look='finn')], **SN)
SFL2 = mk(SFL, pose='pat')
# "Then she looks up."
shot(C(257), C(258), dict(on='rosie', frame='CU', az=-30, el=-8, lens=55, fstop=1.6, focus='rosie', motion='static'), [mk(SRL2, expr='closed', look=None, keys=[[0.3, {'expr': 'neutral', 'look': 'finn'}]]), mk(SFL2, expr='smile', look='rosie')], **SN)
# R "Finn?"
shot(C(258), C(259), dict(on='rosie', frame='CU', az=-30, el=-8, lens=55, fstop=1.6, focus='rosie', motion='push'), [mk(SRL2, expr='shy', look='finn', speaks='R'), mk(SFL2, expr='smile', look='rosie')], **SN)
# F "Yeah?"
shot(C(259), C(260), dict(on='finn', frame='CU', az=20, el=8, lens=55, fstop=1.6, focus='finn', motion='push'), [mk(SFL2, expr='blush', look='rosie', speaks='F'), mk(SRL2, expr='shy', look='finn')], **SN)
# R "You don't have to pretend we're dating only when other people are watching."
shot(C(260), C(261), dict(on='rosie', frame='CU', az=-25, el=-8, lens=60, fstop=1.6, focus='rosie', motion='push', amt=1.5), [mk(SRL2, expr='blush', look='finn', speaks='R'), mk(SFL2, expr='blush', look='rosie')], dust=100, light='night', items=CANDLES)
# "You look at her lips."  "She looks at yours."
shot(C(261), C(262), dict(on='rosie', frame='CU', az=-25, el=-8, lens=65, fstop=1.6, focus='rosie', motion='push'), [mk(SRL2, expr='dreamy', look='finn')], **SN)
shot(C(262), C(263), dict(on='finn', frame='CU', az=20, el=8, lens=65, fstop=1.6, focus='finn', motion='push'), [mk(SFL2, expr='dreamy', look='rosie')], **SN)
# "You lean closer."
shot(C(263), C(264), dict(SC2, pos=[5.0, 3.55, 1.0], target=[5.0, 2.0, 0.7], lens=40, motion='push', amt=1.8), [mk(SFL2, expr='closed', look='rosie', keys=[[0.2, {'pos': [4.77, 2.02, 0.02], 'ease': 18}]]), mk(SRL2, expr='closed', look='finn')], dust=120, light='night', items=CANDLES)
# "And just before your lips touch, her phone starts ringing."
CALL = {'prop': 'PROP_Phone_Call_Landlord', 'pos': [5.45, 2.48, 0.39], 'rz': 180}
shot(C(264), W(264, 6), dict(SC2, pos=[5.0, 3.55, 1.0], target=[5.0, 2.0, 0.7], lens=45, motion='push', amt=1.0), [mk(SFL2, pos=[4.77, 2.02, 0.02], expr='closed', look='rosie'), mk(SRL2, expr='closed', look='finn')], items=CANDLES + [CALL], light='night')
shot(W(264, 6), C(265), dict(pos=[5.45, 2.2, 0.75], target=[5.45, 2.48, 0.4], lens=40, fstop=1.8, motion='static', punch=[0.1, 1.2]), [], items=CANDLES + [dict(CALL, buzz=[0.0, 3.0])], light='night')
# "She groans."  R "I swear, if that's Leo..."
shot(C(265), C(267), dict(on='rosie', frame='MCU', az=-20, lens=45, fstop=1.8, focus='rosie', motion='static'), [mk(SRL, expr='annoyed', look=[5.45, 2.48, 0.4], speaks='R')], items=CANDLES + [dict(CALL, buzz=[0.0, 3.0])], light='night')
# "But it's not Leo."  "It's her landlord."
shot(C(267), C(269), dict(pos=[5.45, 2.25, 0.68], target=[5.45, 2.48, 0.4], lens=45, fstop=1.8, motion='push', amt=1.5), [], items=CANDLES + [dict(CALL, buzz=[0.0, 3.0])], light='night')
# "Her apartment is ready."  "She can move back tomorrow."
shot(C(269), C(271), dict(on='rosie', frame='MCU', az=-25, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(SRL, pose='phone_ear', hold={'R': 'PROP_Phone'}, expr='surprised', look=None, keys=[[1.2, {'expr': 'sad'}]])], **SN)
# "She hangs up and looks at you."
shot(C(271), C(272), dict(SC2, motion='static'), [mk(SRL, pose='phone_look', hold={'R': 'PROP_Phone'}, expr='sad', look='finn'), mk(SFL, expr='sad', look='rosie')], **SN)
# R "Guess you're getting your apartment back."
shot(C(272), C(273), dict(pos=[4.75, 2.95, 1.05], target=[5.6, 2.0, 0.78], lens=38, fstop=1.8, focus='rosie', motion='push'), [mk(SRL, expr='smile', look='finn', speaks='R', pose='hands_lap'), mk(SFL, expr='sad', look='rosie')], **SN)
# "You try to smile."
shot(C(273), C(274), dict(on='finn', frame='CU', az=15, lens=55, fstop=1.6, focus='finn', motion='static'), [mk(SFL, expr='sad', look='rosie', keys=[[0.4, {'expr': 'smile'}]])], **SN)
# F "Finally getting my hoodies back too."
shot(C(274), C(275), dict(on='finn', frame='MCU', az=25, lens=45, fstop=1.8, focus='finn', motion='push'), [mk(SFL, expr='smile', look='rosie', speaks='F'), mk(SRL, expr='smile', look='finn')], **SN)
# R "Yeah. Finally."
shot(C(275), C(276), dict(on='rosie', frame='CU', az=-15, lens=60, fstop=1.6, focus='rosie', motion='push'), [mk(SRL, expr='smile', look='finn', speaks='R', keys=[[1.4, {'expr': 'sad'}]])], **SN)
# "Neither of you laughs."
shot(C(276), C(277), dict(pos=[5.3, 4.4, 1.7], target=[5.3, 2.0, 0.5], lens=26, fstop=2.8, focus='finn', motion='pull', amt=1.5), [mk(SFL, expr='sad', look=None), mk(SRL, expr='sad', look=None)], **SN)

# =======================================================================================================
# THE LAST NIGHT  lines 389-397 (bed, night)
# =======================================================================================================
LF = mk(FINN_N, pos=[8.9, 3.3, LY], rz=0, rx=-90, pose='lie')
LR = mk(ROS_HD, pos=[9.4, 3.3, LY], rz=0, rx=-90, pose='lie')
LFC = dict(pos=[8.92, 3.95, 1.95], target=[8.92, 4.6, 0.8], lens=30, fstop=1.8, focus='finn')
LRC = dict(pos=[9.4, 3.95, 1.95], target=[9.4, 4.6, 0.8], lens=30, fstop=1.8, focus='rosie')
LTOP = dict(pos=[9.15, 3.15, 2.55], target=[9.15, 4.15, 0.6], lens=24, fstop=4.0)
shot(C(277), C(278), dict(LTOP, motion='push', amt=1.2), [mk(LF, expr='closed', look=None), mk(LR, expr='sad', look=None)],drape=BLK, **NI)
shot(C(278), C(279), dict(LFC, motion='push'), [mk(LF, expr='sad', look=None), mk(LR, expr='sad', look=None)],drape=BLK, **NI)
shot(C(279), C(280), dict(LFC, lens=36, motion='push', amt=1.3), [mk(LF, expr='sad', look='rosie')],drape=BLK, **NI)
# "Then Rosie reaches under the blanket and holds your hand."
shot(C(280), C(281), dict(LTOP, pos=[9.15, 3.25, 2.15], target=[9.15, 4.35, 0.8], lens=28, motion='push'),   # their faces + the blanket (hands under it)
     [mk(LF, expr='sad', look=None, keys=[[1.2, {'expr': 'surprised', 'look': 'rosie'}]]), mk(LR, expr='closed', look=None)], dust=50, drape=BLK, **NI)
LF2 = mk(LF); LR2 = mk(LR)       # the hand-hold happens under the blanket (reaching arms poked out of it)
# R "Goodnight, Finn."
shot(C(281), C(282), dict(LRC, motion='push'), [mk(LR2, expr='smile', look='finn', speaks='R'), mk(LF2, expr='surprised', look='rosie')],drape=BLK, **NI)
# F "Goodnight, Rosie."
shot(C(282), C(283), dict(LTOP, motion='push', amt=0.8), [mk(LF2, expr='smile', look='rosie', speaks='F'), mk(LR2, expr='closed', look=None)], dust=40, drape=BLK, fade_out=0.9, **NI)

# =======================================================================================================
# MOVING DAY + THE SKETCHBOOK  lines 398-453 (apartment, day)
# =======================================================================================================
BOXES = [{'prop': 'PROP_MovingBox_Rosie', 'pos': [8.3, 2.0, 0], 'rz': 10}, {'prop': 'PROP_MovingBox_Rosie', 'pos': [8.35, 2.05, 0.32], 'rz': -5},
         {'prop': 'PROP_MovingBox', 'pos': [8.7, 1.5, 0], 'rz': 30}, {'prop': 'PROP_Suitcase_Purple', 'pos': [8.0, 2.6, 0], 'rz': 0}]
DESK_HIDE = ['B_DeskChair']
MF = [9.55, 1.35, 0]; ML = [10.35, 1.45, 0]
MFIN = mk(FINN, pos=MF, rz=face(MF, ML), pose='idle')
MLEO = mk(LEO, pos=ML, rz=face(ML, MF), pose='idle')
MV = dict(items=BOXES, hide=DESK_HIDE)
# "The next morning, Leo comes over to help move her things."
shot(C(283), C(284), dict(pos=[7.6, 0.4, 1.7], target=[9.4, 2.4, 0.7], lens=22, fstop=3.5, focus='leo', motion='truck_r'),
     [mk(LEO, pos=[8.7, 2.4, 0], rz=0, pose='carry_box', expr='happy', look=None, walk=[[0.3, 2.4, [9.9, 1.6, 0]]]),
      mk(ROS_J, pos=[8.2, 3.3, 0], rz=180, pose='carry_box', expr='sad', look=None)], fade_in=0.9, **MV)
# "While Rosie is packing, he pulls you aside."
shot(C(284), C(285), dict(on=['finn', 'leo'], frame='MS', az=0, lens=30, fstop=2.2, focus='leo', motion='push'),
     [mk(MFIN, expr='sad', look=None), mk(MLEO, pose='grab_arm', expr='deadpan', look='finn')], **MV)
# L "So, when are you gonna tell her?"
shot(C(285), C(286), dict(on='leo', frame='MCU', az=-25, lens=45, fstop=1.8, focus='leo', motion='push'), [mk(MLEO, expr='deadpan', look='finn', speaks='L'), mk(MFIN, expr='sad', look='leo')], **MV)
# F "Tell her what?"
shot(C(286), C(287), dict(on='finn', frame='MCU', az=25, lens=45, fstop=1.8, focus='finn', motion='static'), [mk(MFIN, expr='nervous', look='leo', speaks='F'), mk(MLEO, expr='deadpan', look='finn')], **MV)
# L "Finn. You look at this girl like she's the last chicken nugget on Earth."
shot(C(287), C(288), dict(on='leo', frame='MCU', az=-20, lens=45, fstop=1.8, focus='leo', motion='push', punch=[3.0, 1.12]), [mk(MLEO, expr='unimpressed', look='finn', speaks='L', pose='point'), mk(MFIN, expr='nervous', look='leo')], **MV)
# F "She doesn't like me like that."
shot(C(288), C(289), dict(on='finn', frame='MCU', az=20, lens=45, fstop=1.8, focus='finn', motion='push'), [mk(MFIN, expr='sad', look=None, speaks='F'), mk(MLEO, expr='unimpressed', look='finn')], **MV)
# L "Are you actually this stupid?"
shot(C(289), C(290), dict(on='leo', frame='CU', az=-15, lens=55, fstop=1.6, focus='leo', motion='static', punch=[0.2, 1.15]), [mk(MLEO, expr='annoyed', look='finn', speaks='L', pose='facepalm')], **MV)
# F "What?"
shot(C(290), C(291), dict(on='finn', frame='CU', az=15, lens=55, fstop=1.6, focus='finn', motion='static'), [mk(MFIN, expr='surprised', look='leo', speaks='F')], **MV)
# L "Who do you think asked me to call you three weeks ago?"
shot(C(291), C(292), dict(on='leo', frame='MCU', az=-25, lens=45, fstop=1.8, focus='leo', motion='push'), [mk(MLEO, expr='smirk', look='finn', speaks='L', pose='shrug'), mk(MFIN, expr='surprised', look='leo')], **MV)
# "You stare at him."
shot(C(292), C(293), dict(on='finn', frame='CU', az=10, lens=60, fstop=1.6, focus='finn', motion='push', amt=1.5), [mk(MFIN, expr='stunned', look='leo')], **MV)
# F "Rosie?"
shot(C(293), C(294), dict(on='finn', frame='CU', az=-10, lens=60, fstop=1.6, focus='finn', motion='static', punch=[0.1, 1.2]), [mk(MFIN, expr='shock', look='leo', speaks='F')], **MV)
# L "YES! She could've stayed with one of her friends. She specifically asked about you."
shot(C(294), W(294, 1), dict(on='leo', frame='CU', az=-20, lens=50, fstop=1.6, focus='leo', motion='static', shake=5, punch=[0.05, 1.25]), [mk(MLEO, expr='shock', look='finn', speaks='L', pose='hands_up')], **MV)
shot(W(294, 1), C(295), dict(on='leo', frame='MCU', az=-30, lens=45, fstop=1.8, focus='leo', motion='push'), [mk(MLEO, expr='annoyed', look='finn', speaks='L', pose='point'), mk(MFIN, expr='shock', look='leo')], **MV)
# "Before you can answer, Leo grabs a box from your desk and accidentally knocks your sketchbook onto the floor."
# Leo steps to the desk on "grabs", lifts a box on "box", the box swings left on "knocks" and the sketchbook flies off onto the floor.
# (The old camera sat inside Finn's head, and the fall was keyed at the shot's end, so it never showed.)
k0 = C(295)
wt = lambda i: W(295, i) - k0
LDESK = [10.48, 1.08, 0]                       # in front of the desk, facing it (desk top 0.76, front edge y 0.705)
BOXD = [10.45, 0.42, 0.76]; BOXUP = [10.48, 0.76, 0.86]
SKB0 = [10.08, 0.6, 0.765]
knock = wt(13)
shot(C(295), C(296), dict(pos=[11.3, 2.25, 1.95], target=[10.1, 0.75, 0.5], lens=22, fstop=2.8, focus='leo', motion='push', amt=0.6, punch=[knock + 0.3, 1.12]),
     [mk(MFIN, expr='thinking', look='leo', keys=[[knock + 0.3, {'expr': 'shock', 'look': [9.9, 0.95, 0.05]}]]),
      mk(MLEO, pose='idle', expr='happy', look=[10.45, 0.42, 0.9], walk=[[wt(4), wt(5) + 0.35, LDESK]], walk_turn=0,
         keys=[[wt(7) + 0.15, {'pose': 'reach_down'}], [wt(7) + 0.6, {'pose': 'carry_box'}],
               [knock + 0.2, {'expr': 'shock', 'look': [9.9, 0.95, 0.05]}]])],
     items=BOXES + [
         {'prop': 'PROP_MovingBox', 'pos': BOXD, 'path': [[wt(7) + 0.2, BOXD, [0, 0, 0]], [wt(7) + 0.65, BOXUP, [0, 0, 0]], [knock - 0.15, BOXUP, [0, 0, 0]],
                                                         [knock + 0.1, [10.36, 0.8, 0.86], [0, 0, -14]], [knock + 0.45, BOXUP, [0, 0, -4]]]},
         {'prop': 'PROP_Sketchbook_Closed', 'pos': SKB0, 'rz': 15, 'path': [[knock, SKB0], [knock + 0.15, [10.0, 0.76, 0.82]], [knock + 0.5, [9.9, 0.95, 0.02]]], 'spin': [0, 400, 90]}],
     hide=DESK_HIDE + ['B_Sketchbook', 'B_Markers', 'B_Duck', 'B_PencilCase'])
# "It lands open."
SKF = {'prop': 'PROP_Sketch_Window', 'pos': [9.9, 1.0, 0.0], 'rz': 160}
shot(C(296), C(297), dict(pos=[9.9, 1.45, 0.85], target=[9.9, 1.0, 0.02], lens=35, fstop=2.0, motion='push', amt=1.4), [], items=[SKF], hide=DESK_HIDE + ['B_Sketchbook'])
# "And standing right behind him is Rosie."
RDOOR = [8.9, 1.2, 0]
shot(C(297), C(298), dict(on='rosie', frame='MS', az=-20, lens=35, fstop=1.8, focus='rosie', motion='push', punch=[0.8, 1.12]),
     [mk(ROS_J, pos=RDOOR, rz=face(RDOOR, [9.9, 1.0]), pose='idle', expr='curious', look=[9.9, 1.0, 0.0]), mk(MLEO, rz=180, pose='carry_box', expr='shock', look='rosie')], items=[SKF], hide=DESK_HIDE + ['B_Sketchbook'])
# "She picks it up."
# she kneels, both hands go down (below the frame) to the book, she rises with it closed in her hands, hugging it
KNZ = 0.29                                             # kneeling drops the body by the shin length (0.295, measured)
PKP = [9.5, 1.0, 0]
shot(C(298), C(299), dict(pos=[10.75, 1.7, 0.95], target=[9.5, 1.0, 0.8], lens=28, fstop=2.2, focus='rosie', motion='push', amt=0.6),   # frame bottom above her kneeling hands
     [mk(ROS_J, pos=PKP, rz=face(PKP, [9.9, 1.0]), pose='idle', expr='curious', look=[9.9, 1.0, 0.0], hold={'L': {'prop': 'PROP_Sketchbook_Closed', 'at': 0.55}},
         keys=[[0.12, {'legs': 'kneel', 'pos': [9.5, 1.0, -KNZ], 'pose': 'reach_down', 'ease': 8}], [0.55, {'pose': 'reach_down'}],
               [0.95, {'legs': 'stand', 'pos': PKP, 'pose': 'hug_book', 'expr': 'surprised', 'ease': 10}]])],
     items=[dict(SKF, until=0.55)], hide=DESK_HIDE + ['B_Sketchbook'])
# the pages (top-down inserts on the desk)
def page(t0, t1, prop, extra=None):
    shot(t0, t1, dict(pos=[10.2, 0.78, 1.32], target=[10.2, 0.42, 0.77], lens=36, fstop=2.0, motion='push', amt=1.2), [],
         items=[{'prop': prop, 'pos': [10.2, 0.42, 0.765], 'rz': 180}], hide=DESK_HIDE + ['B_Sketchbook', 'B_Laptop', 'B_Stationery', 'B_Duck', 'B_PencilCase', 'B_Markers'], dust=40)
page(C(299), C(300), 'PROP_Sketch_Window')
RSK = mk(ROS_J, pos=[9.7, 1.1, 0], rz=face([9.7, 1.1], [10.2, 0.4]), pose='hug_book', hold={'L': 'PROP_Sketchbook_Closed'})
shot(C(300), C(301), dict(on='rosie', frame='CU', az=-15, lens=55, fstop=1.6, focus='rosie', motion='push'), [mk(RSK, expr='surprised', look=[10.2, 0.4, 0.5])], hide=DESK_HIDE + ['B_Sketchbook'])
page(C(301), C(303), 'PROP_Sketch_Laugh')
page(C(303), C(305), 'PROP_Sketch_Hoodie')
page(C(305), C(307), 'PROP_Sketch_Dance')
shot(C(307), C(308), dict(on='rosie', frame='CU', az=10, lens=60, fstop=1.6, focus='rosie', motion='push', amt=1.4), [mk(RSK, expr='blush', look=[10.2, 0.4, 0.5])], hide=DESK_HIDE + ['B_Sketchbook'], dust=60)
page(C(308), C(310), 'PROP_Sketch_Sleep')
# "I wish she'd stay."  (close on the caption)
shot(C(310), C(311), dict(pos=[9.97, 0.86, 1.1], target=[9.97, 0.56, 0.786], lens=40, fstop=2.8, motion='push', amt=0.8), [],
     items=[{'prop': 'PROP_Sketch_Sleep', 'pos': [10.2, 0.42, 0.765], 'rz': 180}], hide=DESK_HIDE + ['B_Sketchbook', 'B_Laptop', 'B_Stationery', 'B_Duck', 'B_PencilCase', 'B_Markers'], dust=60)
RQ = mk(ROS_J, pos=[9.75, 1.15, 0], rz=face([9.75, 1.15], [9.3, 1.7]), pose='hug_book', hold={'L': 'PROP_Sketchbook_Closed'})
MFQ = [9.3, 1.7, 0]
MF2 = mk(FINN, pos=MFQ, rz=face(MFQ, [9.75, 1.15]), pose='idle')
HS = dict(hide=DESK_HIDE + ['B_Sketchbook'])
# "She looks up at you."  R "Finn... how long?"
shot(C(311), C(312), dict(on='rosie', frame='CU', az=-20, lens=55, fstop=1.6, focus='rosie', motion='push'), [mk(RQ, expr='surprised', look=[10.2, 0.4, 0.5], keys=[[0.4, {'look': 'finn', 'expr': 'neutral'}]]), mk(MF2, expr='stunned', look='rosie')], **HS)
shot(C(312), C(313), dict(on='rosie', frame='MCU', az=-25, lens=45, fstop=1.8, focus='rosie', motion='push'), [mk(RQ, expr='sad', look='finn', speaks='R'), mk(MF2, expr='stunned', look='rosie')], **HS)
# F "Since freshman year."
shot(C(313), C(314), dict(on='finn', frame='MCU', az=25, lens=45, fstop=1.8, focus='finn', motion='push'), [mk(MF2, expr='shy', look='rosie', speaks='F'), mk(RQ, expr='sad', look='finn')], **HS)
# R "Two years?"
shot(C(314), C(315), dict(on='rosie', frame='CU', az=-15, lens=55, fstop=1.6, focus='rosie', motion='static', punch=[0.1, 1.12]), [mk(RQ, expr='surprised', look='finn', speaks='R')], **HS)
# F "Pretty much."
shot(C(315), C(316), dict(on='finn', frame='CU', az=15, lens=55, fstop=1.6, focus='finn', motion='static'), [mk(MF2, expr='nervous', look='rosie', speaks='F')], **HS)
# "She stares at you."
shot(C(316), C(317), dict(on='rosie', frame='CU', az=-5, lens=65, fstop=1.6, focus='rosie', motion='push', amt=1.5), [mk(RQ, expr='blank', look='finn')], **HS)
# "Then she closes the sketchbook, puts it on your desk, and walks out of the room."
# she looks down at the book in her arms (closes it), steps to the desk, lays it down, then walks out (wide: desk, Finn and the door in view)
q = lambda i: W(317, i) - C(317)
RQD = [9.98, 1.02, 0]                          # at the desk's front edge (y 0.705)
put = q(7)
shot(C(317), C(318), dict(pos=[11.25, 2.0, 1.7], target=[9.6, 0.9, 0.7], lens=22, fstop=2.8, focus='rosie', motion='static'),
     [mk(RQ, expr='sad', look=None, hold={'L': {'prop': 'PROP_Sketchbook_Closed', 'until': put + 0.25}},
         keys=[[q(2), {'look': [9.75, 0.95, 0.55], 'expr': 'blank'}], [q(4) + 0.3, {'look': [10.05, 0.5, 0.76]}],
               [put - 0.15, {'pose': 'arms_forward'}], [put + 0.45, {'pose': 'idle', 'look': None}]],
         walk=[[q(4) + 0.1, q(5) + 0.1, RQD], [q(10) + 0.1, C(318) - C(317), [7.4, 1.05, 0]]], walk_turn=face(RQD, [10.05, 0.5])),
      mk(MF2, expr='stunned', look='rosie')],
     items=[{'prop': 'PROP_Sketchbook_Closed', 'pos': [10.02, 0.56, 0.765], 'rz': 10, 'at': put + 0.25}], hide=DESK_HIDE + ['B_Sketchbook'])
# F "I think I'm gonna throw up."
shot(C(318), C(319), dict(on='finn', frame='CU', az=15, lens=55, fstop=1.6, focus='finn', motion='push'), [mk(MFIN, expr='disgust', look='leo', speaks='F', pose='hand_chest')], **HS)
# L "Bro, go after her!"
shot(C(319), C(320), dict(on='leo', frame='MCU', az=-25, lens=45, fstop=1.8, focus='leo', motion='static', punch=[0.2, 1.15]), [mk(MLEO, expr='angry', look='finn', speaks='L', pose='point'), mk(MFIN, expr='disgust', look='leo')], **HS)
# "But you can't move."
shot(C(320), C(321), dict(on='finn', frame='MS', az=0, lens=35, fstop=2.0, focus='finn', motion='pull'), [mk(MFIN, expr='blank', look=None)], **HS)
# "You hear the front door open."  "And then it closes."
shot(C(321), C(323), dict(pos=[1.65, 2.0, 1.45], target=[1.0, 0.0, 1.1], lens=30, fstop=2.4, motion='static'), [],
     rot_keys=[[0.2, 'Door_Front_Hinge', 0], [0.9, 'Door_Front_Hinge', -70], [C(322) - C(321) + 0.1, 'Door_Front_Hinge', -70], [C(322) - C(321) + 0.6, 'Door_Front_Hinge', 0]])   # opens, then closes
# "For two years, you've been waiting for the perfect moment to tell her how you feel."
shot(C(323), C(324), dict(on='finn', frame='MS', az=10, el=10, lens=32, fstop=2.0, focus='finn', motion='push'),
     [mk(FINN, pos=[9.35, 3.15, 0.60], rz=0, legs='sit', pose='hands_lap', expr='sad', look=None)], **HS)
# "And somehow, you've managed to waste every single one."
shot(C(324), C(325), dict(on='finn', frame='MCU', az=-10, lens=45, fstop=1.8, focus='finn', motion='push', amt=1.3),
     [mk(FINN, pos=[9.35, 3.15, 0.60], rz=0, legs='sit', pose='facepalm', expr='cry', look=None)], dust=40, **HS)
# "Then you notice something on your pillow."
CLIP = {'prop': 'PROP_HairClip_Pink', 'pos': [9.75, 4.45, 0.66], 'rz': 30}
shot(C(325), C(326), dict(on='finn', frame='MCU', az=20, lens=45, fstop=1.8, focus='finn', motion='static'),
     [mk(FINN, pos=[9.35, 3.15, 0.60], rz=0, legs='sit', pose='hands_lap', expr='sad', look=None, keys=[[0.6, {'look': [9.75, 4.45, 0.66], 'expr': 'surprised'}]])], items=[CLIP], **HS)
# "A little gold hair clip."  "Hers."
shot(C(326), C(328), dict(pos=[9.75, 4.05, 0.95], target=[9.75, 4.45, 0.66], lens=45, fstop=1.6, motion='push', amt=1.6), [], items=[CLIP], dust=60, **HS)
# "You pick it up, stare at it for a second, and suddenly decide you're done being an idiot."
CLIPH = [9.6, 3.85, 0.95]       # the clip in his right hand (phone_look hand, measured)
shot(C(328), W(328, 10), dict(on='finn', frame='MCU', az=-20, lens=45, fstop=1.8, focus='finn', motion='push'),
     [mk(FINN, pos=[9.4, 3.6, 0], rz=180, pose='phone_look', hold={'R': 'PROP_HairClip_Pink'}, expr='sad', look=CLIPH, keys=[[1.2, {'expr': 'thinking'}]])], **HS)
shot(W(328, 10), C(329), dict(on='finn', frame='CU', az=10, el=-10, lens=50, fstop=1.6, focus='finn', motion='static', punch=[0.5, 1.25]),
     [mk(FINN, pos=[9.4, 3.6, 0], rz=180, pose='phone_look', hold={'R': 'PROP_HairClip_Pink'}, expr='thinking', look=CLIPH, keys=[[0.6, {'expr': 'determined', 'look': [9.4, 5.0, 1.15], 'pose': 'hand_chest'}]])], **HS)

# =======================================================================================================
# THE PARKING LOT  lines 454-495 (apartment set, outside, day)
# =======================================================================================================
RC = [29.4, 5.6, 0]; FC = [29.45, 6.45, 0]
PRS = mk(ROS_J, pos=RC, rz=face(RC, FC), pose='idle')
PFN = mk(FINN, pos=FC, rz=face(FC, RC), pose='idle')
# "You run out of your apartment, down the stairs, and into the parking lot."
r0 = C(329)
shot(C(329), C(330), dict(pos=[26.0, 9.0, 1.4], target=[32.5, 13.0, 1.4], lens=24, fstop=4.0, focus='finn', motion='static'),
     [mk(FINN, pos=[30.4, 14.4, 2.25], rz=-90, pose='idle', expr='grit', look=None,
         walk=[[0.0, 1.5, [34.6, 14.3, 0.27], {'run': True}], [1.5, 3.2, [30.6, 8.6, 0.0], {'run': True}]])], dust=80)
# F "ROSIE!"
shot(C(330), C(331), dict(on='finn', frame='MCU', az=0, el=-8, lens=40, fstop=1.8, focus='finn', motion='static', punch=[0.1, 1.2]),
     [mk(FINN, pos=[30.6, 8.6, 0], rz=face([30.6, 8.6], RC), pose='hands_up', expr='shock', look=[29.4, 5.6, 1.4], speaks='F')])
# "She's standing beside a car, putting her suitcase inside."
shot(C(331), C(332), dict(pos=[31.4, 5.2, 1.3], target=[29.0, 5.4, 0.9], lens=30, fstop=2.4, focus='rosie', motion='truck_l'),
     [mk(ROS_J, pos=RC, rz=face(RC, [28.2, 4.6]), pose='carry_box', expr='sad', look=[28.2, 4.6, 0.8])])
# "She turns around."  R "Finn?"
shot(C(332), C(334), dict(on='rosie', frame='MCU', az=-20, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(ROS_J, pos=RC, rz=face(RC, [28.2, 4.6]), pose='carry_box', expr='sad', look=None, keys=[[0.3, {'rz': face(RC, FC), 'pose': 'idle', 'look': [30.6, 8.6, 1.4]}], [0.9, {'expr': 'surprised'}]], speaks='R')])
# "You stop in front of her, completely out of breath."
shot(C(334), C(335), dict(on=['finn', 'rosie'], frame='MS', az=0, lens=30, fstop=2.2, focus='finn', motion='truck_r'),
     [mk(FINN, pos=[30.3, 8.0, 0], rz=face([30.3, 8.0], FC), pose='idle', expr='grit', look='rosie', walk=[[0.0, 1.0, FC, {'run': True}]], walk_turn=face(FC, RC),
         keys=[[1.2, {'pose': 'hands_lap', 'expr': 'flustered'}]]), mk(PRS, expr='surprised', look='finn')])
PL = dict(dust=60)
def pf(t0, t1, expr, speaks=False, **kw):
    c = mk(PFN, expr=expr, look='rosie'); c.update(kw)
    if speaks: c['speaks'] = 'F'
    return c
def pr(expr, speaks=False, **kw):
    c = mk(PRS, expr=expr, look='finn'); c.update(kw)
    if speaks: c['speaks'] = 'R'
    return c
FCU = dict(on='finn', frame='MCU', az=25, lens=45, fstop=1.8, focus='finn', motion='push')
RCU = dict(on='rosie', frame='MCU', az=-25, lens=45, fstop=1.8, focus='rosie', motion='push')
FCC = dict(on='finn', frame='CU', az=15, lens=55, fstop=1.6, focus='finn', motion='push')
RCC = dict(on='rosie', frame='CU', az=-15, lens=55, fstop=1.6, focus='rosie', motion='push')
TWO2 = dict(on=['finn', 'rosie'], frame='MS', az=0, lens=32, fstop=2.0, focus='rosie', motion='push')
shot(C(335), C(336), FCU, [pf(0, 0, 'flustered', True), pr('surprised')], **PL)                           # "I don't want you to leave."
shot(C(336), C(337), RCC, [pr('surprised')], **PL)                                                        # "She looks at you."
shot(C(337), C(338), RCU, [pr('smile', True, pose='shrug'), pf(0, 0, 'flustered')], **PL)                 # "Finn, I'm moving twenty minutes away..."
shot(C(338), C(339), FCU, [pf(0, 0, 'nervous', True, pose='hands_up'), pr('smile')], **PL)                # "No, I mean... I don't want this to end."
shot(C(339), C(340), FCC, [pf(0, 0, 'blush', True)], **PL)                                             # "I like waking up next to you."
shot(C(340), C(341), RCC, [pr('blush', keys=[[0.3, {'expr': 'smile'}]])], **PL)                         # "She starts smiling."
shot(C(341), C(342), FCU, [pf(0, 0, 'nervous', True), pr('smile')], **PL)                                 # "And I hated pretending to be your boyfriend."
shot(C(342), C(343), RCC, [pr('smile', keys=[[0.3, {'expr': 'sad'}]])], **PL)                           # "Her smile disappears."
shot(C(343), C(344), RCU, [pr('sad', True), pf(0, 0, 'nervous')], **PL)                                  # "You hated it?"
shot(C(344), C(345), dict(FCC, amt=1.5), [pf(0, 0, 'blush', True)], dust=100)                             # "Because I wanted it to be real."
shot(C(345), C(346), TWO2, [pr('laugh'), pf(0, 0, 'surprised')], **PL)                                   # "Then she starts laughing."
shot(C(346), C(347), RCU, [pr('laugh', True, pose='facepalm')], **PL)                                     # "Finn, you're unbelievable."
shot(C(347), C(348), FCC, [pf(0, 0, 'surprised', True)], **PL)                                           # "What?"
shot(C(348), W(348, 6), RCU, [pr('smile', True, pose='shrug'), pf(0, 0, 'surprised')], **PL)             # "I didn't need a fake boyfriend."
shot(W(348, 6), C(349), RCC, [pr('tease', True)], **PL)                                                   # "I wanted an excuse to take you to that party."
shot(C(349), C(350), RCU, [pr('smirk', True, keys=[[1.8, {'pose': 'shrug', 'expr': 'wink'}]])], **PL)  # "And the coffee mugs? I can reach them."
shot(C(350), C(351), dict(FCC, motion='static', punch=[0.05, 1.3], shake=4), [pf(0, 0, 'shock', True, pose='hands_up')], **PL)   # "WAIT, WHAT?"
shot(C(351), C(352), RCU, [pr('tease', True), pf(0, 0, 'shock')], **PL)                                   # "And when I asked if you'd ever been in love..."
# "Everything suddenly makes sense."  "Every little moment."  "Every stupid excuse."  "Every time she got a little too close."
shot(C(352), C(353), dict(on='finn', frame='CU', az=0, lens=60, fstop=1.6, focus='finn', motion='push', amt=1.6), [pf(0, 0, 'thinking')], dust=120)
shot(C(353), C(354), dict(on='rosie', frame='CU', az=8, lens=55, fstop=1.6, focus='rosie', motion='push'), [mk(ROS_HD, pos=[2.95, 4.25, 0], rz=0, pose='idle', expr='blush', look='cam')], dust=90)
# R "I practically handed you a girlfriend," she says, "and you kept trying to give her back."
shot(C(354), C(356), RCU, [pr('smirk', True, pose='point'), pf(0, 0, 'flustered')], **PL)
shot(C(356), C(357), RCC, [pr('tease', True)], **PL)
# "You both start laughing."
shot(C(357), C(358), TWO2, [pr('laugh'), pf(0, 0, 'laugh')], dust=80)
# "Then you take her hand."
FH = [29.44, 6.14, 0]                                  # one step in: 0.54 m from her, hands meet halfway at z 0.68 (take_hand, solved)
shot(C(358), C(359), dict(pos=[30.55, 5.9, 1.0], target=[29.37, 5.88, 0.66], lens=36, fstop=1.8, focus='finn', motion='push'),
     [pr('happy', keys=[[0.75, {'pose': 'take_hand'}]]), pf(0, 0, 'smile', keys=[[0.35, {'pos': FH, 'ease': 12}], [0.75, {'pose': 'take_hand'}]])], **PL)
PFN = mk(FINN, pos=FH, rz=face(FH, RC), pose='idle')
# F "So... can I take you on an actual date?"
shot(C(359), C(360), FCU, [pf(0, 0, 'blush', True, pose='take_hand'), pr('happy', pose='take_hand')], **PL)
# "She steps closer."
KR = [29.43, 5.68, 0]                                  # she steps closer: 0.46 m (party hug spacing, hands solved for it)
PRK = mk(PRS, pos=KR)
# R "Only if you do something first."
shot(C(360), C(361), RCC, [mk(PRK, expr='tease', look='finn', speaks='R', pose='take_hand')], **PL)
# F "What?"
shot(C(361), C(362), FCC, [pf(0, 0, 'surprised', True, pose='idle')], **PL)
# "She wraps her arms around your neck."
shot(C(362), C(363), dict(pos=[30.75, 5.4, 1.15], target=[29.43, 5.97, 0.92], lens=34, fstop=2.0, focus='rosie', motion='push'),
     [mk(PRK, expr='smile', look='finn', pose='idle', keys=[[0.3, {'pose': 'arms_neck', 'tilt': 18}]]), pf(0, 0, 'blush', keys=[[0.6, {'pose': 'hands_waist', 'tilt': 18}]])], dust=100)
# R "Something you've been too scared to do for three weeks."
shot(C(363), C(364), dict(RCC, az=-30, amt=1.5), [mk(PRK, expr='tease', look='finn', speaks='R', pose='arms_neck', tilt=18), pf(0, 0, 'blush', pose='hands_waist', tilt=18)], dust=100)
# "You smile, pull her closer, and finally kiss her."
KF = [29.44, 6.10, 0]                                  # 0.42 m: faces meet, heads (0.41) tilted apart
shot(C(364), W(364, 4), dict(pos=[30.6, 5.9, 1.25], target=[29.43, 5.9, 1.12], lens=38, fstop=1.6, focus='rosie', motion='push', amt=1.3),
     [pf(0, 0, 'smile', pose='hands_waist', tilt=18, keys=[[0.4, {'pos': KF, 'ease': 12, 'expr': 'closed'}]]), mk(PRK, expr='closed', look='finn', pose='arms_neck', tilt=18)], dust=130)
shot(W(364, 4), C(365), dict(pos=[31.3, 5.75, 1.15], target=[29.43, 5.95, 0.85], lens=32, fstop=2.2, focus='rosie', motion=['pull', 'crane_up'], amt=1.5),
     [pf(0, 0, 'closed', pos=KF, pose='hands_waist', tilt=18), mk(PRK, expr='closed', look='finn', pose='arms_neck', tilt=18)], dust=150)

# =======================================================================================================
# IT WAS ALL A DREAM  lines 496-515 (apartment, early morning)
# =======================================================================================================
ALARM = dict(pos=[10.15, 4.3, 0.8], target=[10.4, 4.78, 0.68], lens=45, fstop=1.6)
shot(C(365), C(366), dict(ALARM, motion='static', shake=8, punch=[0.02, 1.2]), [])
shot(C(366), C(367), dict(ALARM, lens=55, motion='static', shake=8, punch=[0.02, 1.2]), [])
shot(C(367), C(368), dict(ALARM, lens=70, motion='static', shake=8, punch=[0.02, 1.2]), [])
DF_ = mk(FSP, expr='closed')                          # on his side (same as the flashlight night), arms around the pillow
DPIL = {'prop': 'PROP_Pillow', 'pos': [9.10, 4.02, 0.75], 'rot': [90, 0, 90], 'scale': 0.8}   # upright against his chest, length along his body
DHC = dict(CAM_FS)                                     # over the pillow, at his face
# "You open your eyes."
shot(C(368), C(369), dict(DHC, motion='static'), [mk(DF_, expr='closed', look=None, keys=[[0.3, {'expr': 'sleepy'}]])], items=[DPIL])
# "You're hugging a pillow."
shot(C(369), C(370), dict(pos=[9.05, 3.2, 2.45], target=[9.05, 4.05, 0.6], lens=24, fstop=4.0, motion='push', amt=0.8), [mk(DF_, expr='dreamy', look=None, keys=[[0.6, {'expr': 'surprised'}]])], items=[DPIL])
# F "Rosie?"
shot(C(370), C(371), dict(DHC, motion='push'), [mk(DF_, expr='curious', look=None, speaks='F')], items=[DPIL])
# "You look around the bedroom."
DSIT = mk(FINN_N, pos=[9.35, 3.15, 0.60], rz=0, legs='sit', pose='hands_lap')
shot(C(371), C(372), dict(pos=[7.6, 0.4, 1.7], target=[9.4, 2.6, 0.8], lens=22, fstop=3.5, focus='finn', motion='truck_r'), [mk(DSIT, expr='curious', look=[8.0, 2.6, 1.0], keys=[[0.6, {'look': [10.6, 2.0, 1.0]}]])])
# "Her suitcase is gone."
shot(C(372), C(373), dict(pos=[8.6, 1.8, 0.9], target=[8.0, 2.6, 0.2], lens=32, fstop=2.0, motion='push'), [])
# "Even the little gold hair clip is missing."
shot(C(373), C(374), dict(pos=[9.75, 4.05, 0.95], target=[9.75, 4.45, 0.66], lens=45, fstop=1.6, motion='push', amt=1.5), [])
# "You rush into the kitchen."
shot(C(374), C(375), dict(pos=[4.6, 1.0, 1.6], target=[2.0, 3.0, 1.0], lens=24, fstop=3.0, focus='finn', motion='truck_l'),
     [mk(FINN_N, pos=[6.6, 1.1, 0], rz=90, pose='idle', expr='curious', look=None, walk=[[0.0, 1.2, [3.4, 2.2, 0], {'run': True}]], walk_turn=face([3.4, 2.2], [2.0, 2.85]))],
     hide=['K_CerealBowl', 'K_CerealBox', 'K_Milk'])
# "Nobody's there."
shot(C(375), C(376), dict(pos=[0.6, 0.6, 1.5], target=[2.5, 3.2, 1.0], lens=24, fstop=3.5, motion='static'), [], hide=['K_CerealBowl', 'K_CerealBox', 'K_Milk'])
# "Just one mug on the counter."
shot(C(376), C(377), dict(pos=[1.38, 2.55, 1.12], target=[1.38, 2.97, 0.93], lens=40, fstop=1.6, motion='push', amt=1.5), [], hide=['K_CerealBowl', 'K_CerealBox', 'K_Milk'], dust=60)
# "It was all a dream."
shot(C(377), C(378), dict(on='finn', frame='CU', az=-5, lens=60, fstop=1.6, focus='finn', motion='push', amt=1.8),
     [mk(FINN_N, pos=[3.4, 2.2, 0], rz=face([3.4, 2.2], [2.0, 2.85]), pose='idle', expr='sad', look=None)], hide=['K_CerealBowl', 'K_CerealBox', 'K_Milk'], dust=40)
# "You walk back into your bedroom, sit on the edge of your bed, and let out a quiet sigh."
shot(C(378), C(379), dict(on='finn', frame='MS', az=15, el=8, lens=32, fstop=2.2, focus='finn', motion='push'), [mk(DSIT, expr='sad', look=None, keys=[[2.6, {'expr': 'closed'}]])])
# ---- the rest is told over the city at sunrise (the user: no going back to the house) ----------------------
# toon city set (sets/city: pastel blocks, low sun in +X); slow aerial fly-overs, the camera moves `move` metres per shot
AER = dict(fstop=0, clip_start=1.0, clip_end=3000, motion='static')
# "Outside, the sun rises over the city, and another ordinary morning begins."
shot(C(379), C(380), dict(AER, pos=[-210, -70, 70], target=[60, 10, 20], lens=26, move=[45, 12, -6]), [], set='city')
# "But for you, there was an entire little life that ended before breakfast."
shot(C(380), C(381), dict(AER, pos=[-40, -170, 95], target=[20, -10, 0], lens=30, move=[40, 0, 0]), [], set='city')
# "Have you ever had a dream so beautiful that you wished you never woke up?"  "Tell me about it in the comments."
shot(C(381), C(382), dict(AER, pos=[120, -110, 45], target=[-30, 30, 25], lens=28, move=[-25, 20, 4]), [], set='city')
shot(C(382), C(383), dict(AER, pos=[-150, 60, 80], target=[120, -20, 30], lens=24, move=[-15, 5, 25]), [], set='city')

# every shot with Rosie lying on the couch gets the cushion under her shoulders
# (no head pillow: the user wants her just lying on the couch)
# flashlight scene: Rosie's pillow under her head wherever the bed's right pillow is hidden
for s_ in S:
    if 'B_Pillow1' in s_.get('hide', []) and RPIL not in s_.setdefault('items', []):
        s_['items'] = s_['items'] + [RPIL]
S.sort(key=lambda s: s['t0'])
for k, s in enumerate(S, 1):          # names follow time order: s001, s002, ...
    s['name'] = 's%03d' % k
if os.environ.get('SHOTS_TRACE'):
    json.dump(TRACE, open(os.path.join(D, 'shots_trace.json'), 'w'))
json.dump(S, open(os.path.join(D, 'shots.json'), 'w'), indent=1)
gaps = [(a['name'], b['name']) for a, b in zip(S, S[1:]) if abs(a['t1'] - b['t0']) > 1e-6]
print(len(S), 'shots, %.1fs' % (S[-1]['t1'] - S[0]['t0']), '| gaps/overlaps:', gaps or 'none')
