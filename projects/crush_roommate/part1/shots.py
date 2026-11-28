"""
Shot list for part 1 -> shots.json.  python projects/crush_roommate/part1/shots.py
Times are on the voice-over timeline (audio/timeline.json). Apartment layout: see src/sets/apartment.py
"""
import json, os
D = os.path.dirname(os.path.abspath(__file__))

# ---- timing helpers: shots are tied to SCRIPT LINES / WORDS, not seconds, so they follow any new voice-over
TL = json.load(open(os.path.join(os.path.dirname(D), 'audio', 'timeline.json'), encoding='utf-8'))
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
def shot(name, t0, t1, cam, chars=(), set='apartment', light='day', **kw):
    s = dict(name=name, set=set, light=light, t0=t0, t1=t1, cam=cam, chars=list(chars)); s.update(kw); S.append(s)

# 0:00  "There's a girl standing in your kitchen,"
HB = {'R': 'PROP_Spoon', 'L': 'K_CerealBowl'}
shot('s001', C(0), W(0, 7), dict(pos=[4.9, 0.35, 1.65], target=[1.9, 2.5, 1.0], lens=24, fstop=4.0, focus='rosie', motion=['truck_l', 'push'], amt=1.2),
     [ch(ROSIE, pose='eat', expr='neutral', look=[1.9, 1.2, 1.0], hold=HB,
         keys=[[0.8, {'pose': 'hold_bowl'}], [1.5, {'pose': 'eat'}]])])
#       "wearing your hoodie,"
shot('s002', W(0, 7), W(0, 10), dict(on='rosie', frame='MS', az=-15, el=-4, lens=40, fstop=2.2, focus='rosie', motion='crane_up'),
     [ch(ROSIE, pose='hold_bowl', expr='neutral', look=[1.9, 1.0, 1.1], hold=HB)])
#       "eating your cereal,"
shot('s003', W(0, 10), W(0, 13), dict(on='rosie', frame='MCU', az=18, lens=50, fstop=1.8, focus='rosie', shift=0.08, push=0.04),
     [ch(ROSIE, pose='eat', expr='cat', look=[1.75, 1.1, 1.2], hold=HB, keys=[[0.45, {'pose': 'hold_bowl', 'expr': 'happy'}]])])
#       "and looking at you like she's been living here for years."
shot('s004', W(0, 13), C(1), dict(on='rosie', frame='MCU', az=0, lens=40, fstop=2.0, focus='rosie', motion=['push', 'orbit_r']),
     [ch(ROSIE, pose='hold_bowl', expr='neutral', look='cam', hold=HB, keys=[[1.0, {'expr': 'smirk'}]])])
# "Not just any girl. Rosie Hart."
shot('s005', C(1), C(3), dict(on='rosie', frame='CU', az=-10, lens=55, fstop=1.6, focus='rosie', motion=['push', 'truck_r']),
     [ch(ROSIE, pose='hold_bowl', expr='smile', look='cam', hold=HB, keys=[[1.0, {'expr': 'wink'}], [1.6, {'expr': 'smile'}]])], dust=60)
# "The girl you've had a crush on since your first year of college."
shot('s006', C(3), C(4), dict(on='finn', frame='MCU', az=20, lens=45, fstop=2.0, focus='finn', motion=['push', 'orbit_l']),
     [ch(FINN, pose='idle', expr='dreamy', look='rosie', keys=[[1.6, {'expr': 'love'}]]),
      ch(ROSIE, pose='hold_bowl', expr='smile', look='finn')])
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
     [ch(ROSIE, pose='hold_bowl', expr='neutral', look=[2.3, 0.6, 0.8], hold=HB)])
# Rosie: "Morning, roomie."
shot('s010', C(6), C(7), dict(on='rosie', frame='MCU', az=-22, lens=45, fstop=2.0, focus='rosie', push=0.04),
     [ch(ROSIE, pose='hold_bowl', expr='smile', look='finn', speaks='R', hold={'R': 'PROP_Spoon'},
         keys=[[0.25, {'pose': 'small_wave', 'expr': 'happy'}]]),
      ch(FINN, pose='idle', expr='stunned', look='rosie')])
# "You look at her."
shot('s011', C(7), C(8), dict(on='finn', frame='MCU', az=15, lens=50, fstop=1.8, focus='finn', motion='static', punch=[0.15, 1.3]),
     [ch(FINN, pose='idle', expr='shock', look='rosie'), ch(ROSIE, pose='hold_bowl', expr='smile', look='finn', hold=HB)])
# "You look at your front door."
shot('s012', C(8), C(9), dict(pos=[2.1, 1.75, 1.45], target=[1.0, 0.0, 1.05], lens=35, fstop=2.8, push=0.10),
     [ch(FINN, pose='idle', expr='stunned', look=[1.0, 0.0, 1.1])])
# "You look back at her."
shot('s013', C(9), C(10), dict(on='finn', frame='CU', az=12, lens=50, fstop=1.8, focus='finn'),
     [ch(FINN, pose='idle', expr='stunned', look=[1.0, 0.0, 1.1], keys=[[0.35, {'look': 'rosie', 'expr': 'blank'}]]),
      ch(ROSIE, pose='hold_bowl', expr='smile', look='finn', hold=HB)])
# Finn: "Am I dead?"
shot('s014', C(10), C(11), dict(on='finn', frame='CU', az=38, lens=55, fstop=1.6, focus='finn', motion='static', punch=[0.05, 1.22]),
     [ch(FINN, pose='idle', expr='blank', look='rosie', speaks='F'), ch(ROSIE, pose='hold_bowl', expr='smile', look='finn', hold=HB)])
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
     [ch(ROSIE, pose='hold_bowl', expr='smile', look='finn', hold=HB), ch(FINN, pose='idle', expr='blank', look='rosie')])

# ---- intro montage (day, Finn in his normal clothes)
SC = [5.3, 3.35, 0]
shot('s018', C(13), W(13, 5), dict(on='finn', frame='MS', az=8, el=-6, lens=35, fstop=2.0, focus='finn', motion=['push', 'truck_r']),
     [mk(FINN_OUT, pos=SC, rz=0, pose='idle', expr='smile', look='cam', keys=[[0.35, {'pose': 'small_wave', 'expr': 'happy'}]])], dust=50)
shot('s019', W(13, 5), W(13, 8), dict(on='finn', frame='MCU', az=-25, lens=40, fstop=1.8, focus='finn', motion=['orbit_l', 'push']),
     [mk(FINN_OUT, pos=[9.95, 1.15, 0], rz=8, pose='think', expr='thinking', look=[10.0, 0.35, 0.8], keys=[[0.6, {'expr': 'sleepy'}]])],
     hide=['B_DeskChair'])
shot('s020', W(13, 8), C(14), dict(pos=[0.45, 4.55, 2.35], target=[5.0, 1.4, 0.55], lens=18, fstop=5.6, motion='truck_r', amt=1.4),
     [mk(FINN_OUT, mark='Liv_Sofa_R', legs='sit', pose='relaxed', expr='neutral', look=TV)], dust=70)
shot('s021', C(14), C(15), dict(on='finn', frame='MS', az=12, lens=35, fstop=2.0, focus='finn', motion='push'),
     [mk(FINN_OUT, mark='Liv_Sofa_R', legs='sit', pose='relaxed', expr='neutral', look='cam', keys=[[0.4, {'pose': 'shrug', 'expr': 'deadpan'}]])])
# "College,"
shot('s022', C(15), W(15, 1), dict(on='finn', frame='MCU', az=-40, lens=45, fstop=1.8, focus='finn', motion='truck_l'),
     [mk(FINN_OUT, pos=[9.95, 1.15, 0], rz=8, pose='gamepad', expr='sleepy', look=[10.0, 0.3, 0.75])], hide=['B_DeskChair'])
# "video games,"
shot('s023', W(15, 1), W(15, 3), dict(on='finn', frame='CU', az=-10, lens=50, fstop=1.6, focus='finn', motion='static', punch=[0.15, 1.18]),
     [mk(FINN_OUT, mark='Liv_Sofa_L', legs='sit', pose='gamepad', expr='grit', look=TV, hold={'R': 'PROP_Gamepad'})], light='night')
# "drawing comics,"
shot('s024', W(15, 3), W(15, 5), dict(pos=[10.45, 0.42, 1.0], target=[9.97, 1.15, 1.3], lens=28, fstop=2.0, focus='finn', motion='push'),
     [mk(FINN_OUT, pos=[9.95, 1.15, 0], rz=8, pose='eat', expr='happy', look=[10.05, 0.45, 0.76], hold={'R': 'PROP_Pen'})],
     hide=['B_DeskChair', 'B_Sketchbook'], items=[{'prop': 'PROP_Sketchbook_Open', 'pos': [10.0, 0.52, 0.765], 'rz': 175}])
# "and occasionally remembering to eat something that isn't instant noodles."
shot('s025', W(15, 5), C(16), dict(on='finn', frame='MS', az=-15, lens=35, fstop=2.0, focus='finn', motion=['truck_l', 'push']),
     [mk(FINN_OUT, mark='Kit_Island_Front', pose='eat', expr='deadpan', look=[1.75, 1.6, 1.0], hold={'R': 'PROP_Spoon', 'L': 'K_CerealBowl'},
         keys=[[rel(W(15, 12), W(15, 5)), {'expr': 'sad', 'pose': 'hold_bowl'}]])])

# ---- last night: Leo's call (living room at night, TV glow)
LT = mk(FINN_OUT, mark='Liv_Sofa_L', legs='sit', pose='gamepad', look=TV, hold={'R': 'PROP_Gamepad'})
PHONE_SOFA = {'prop': 'PROP_Phone_Call', 'pos': [5.32, 1.3, 0.58], 'rz': 180}
shot('s026', C(16), W(16, 2), dict(pos=[5.55, 0.3, 1.95], target=[5.1, 4.6, 0.85], lens=24, fstop=2.8, focus='finn', motion='push', amt=1.5),
     [mk(LT, expr='grit')], light='night', items=[PHONE_SOFA], dust=30)
shot('s027', W(16, 2), C(17), dict(pos=[5.33, 1.72, 1.02], target=[5.32, 1.3, 0.58], lens=40, fstop=2.0, motion='push', amt=1.6),
     [mk(LT, expr='grit')], light='night', items=[dict(PHONE_SOFA, buzz=[0.0, 3.0])])
# Leo at his place: tight shots, background melted to bokeh
LEO_P = [9.1, 2.0, 0]
LEOC = mk(LEO, pos=LEO_P, rz=-12, pose='phone_ear', hold={'R': 'PROP_Phone'}, speaks='L')
shot('s028', C(17), W(17, 5), dict(on='leo', frame='MCU', az=18, lens=50, fstop=1.4, focus='leo', motion=['push', 'truck_r']),
     [mk(LEOC, expr='happy', look='cam', keys=[[0.9, {'expr': 'smile'}]])], light='night')
shot('s029', W(17, 5), W(17, 13), dict(on='finn', frame='MCU', az=-20, lens=45, fstop=1.8, focus='finn', motion='orbit_r'),
     [mk(LT, expr='grit', keys=[[1.2, {'expr': 'deadpan'}]])], light='night', items=[PHONE_SOFA])
shot('s030', W(17, 13), W(17, 17), dict(on='leo', frame='CU', az=-15, lens=55, fstop=1.4, focus='leo', motion='push'),
     [mk(LEOC, expr='surprised', look='cam', pose='phone_ear', keys=[[0.8, {'expr': 'nervous'}]])], light='night')
shot('s031', W(17, 17), W(17, 20), dict(pos=[5.75, 3.2, 0.75], target=[4.75, 1.3, 0.95], lens=28, fstop=2.2, focus='finn', motion='truck_l', roll=5),
     [mk(LT, expr='grit')], light='night', items=[PHONE_SOFA])
shot('s032', W(17, 20), C(18), dict(on='leo', frame='MS', az=10, lens=40, fstop=1.6, focus='leo', motion=['truck_l', 'push']),
     [mk(LEOC, expr='unimpressed', look='cam', keys=[[1.4, {'pose': 'shrug', 'expr': 'deadpan'}], [2.6, {'pose': 'phone_ear', 'expr': 'smile'}]])],
     light='night')
shot('s033', C(18), C(19), dict(on='finn', frame='CU', az=15, lens=55, fstop=1.6, focus='finn', motion='push'),
     [mk(LT, expr='deadpan', speaks='F')], light='night')
shot('s034', C(19), C(20), dict(on='leo', frame='CU', az=22, lens=55, fstop=1.4, focus='leo', motion='orbit_l'),
     [mk(LEOC, expr='smirk', look='cam', keys=[[1.6, {'expr': 'bigsmile'}]])], light='night')
shot('s035', C(20), C(21), dict(on='finn', frame='MCU', az=-25, lens=45, fstop=1.8, focus='finn', motion='truck_r'),
     [mk(LT, expr='annoyed', speaks='F')], light='night', items=[PHONE_SOFA])
shot('s036', C(21), C(22), dict(on='leo', frame='CU', az=0, lens=55, fstop=1.4, focus='leo', motion='push', punch=[rel(W(21, 5), C(21)), 1.15]),
     [mk(LEOC, expr='smile', look='cam', keys=[[rel(W(21, 3), C(21)), {'expr': 'tease'}]])], light='night')
shot('s037', C(22), C(23), dict(on='finn', frame='CU', az=-8, lens=60, fstop=1.6, focus='finn', motion='push', amt=1.6),
     [mk(LT, expr='grit')], light='night')
shot('s038', C(23), W(23, 9), dict(pos=[3.95, 0.65, 1.5], target=[5.35, 4.7, 0.95], lens=28, fstop=2.4, focus=None, motion='truck_r'),
     [mk(LT, expr='grit')], light='night')
shot('s039', W(23, 9), C(24), dict(on='finn', frame='MCU', az=20, lens=45, fstop=1.8, focus='finn', motion=['push', 'crane_up']),
     [mk(LT, expr='grit', keys=[[0.5, {'expr': 'dreamy'}]])], light='night', dust=50)
shot('s040', C(24), C(25), dict(on='finn', frame='MS', az=-12, lens=35, fstop=2.0, focus='finn', motion='truck_l'),
     [mk(LT, expr='deadpan', speaks='F', keys=[[1.2, {'expr': 'smile'}]])], light='night', items=[PHONE_SOFA])
shot('s041', C(25), C(26), dict(on='leo', frame='CU', az=-20, el=-8, lens=50, fstop=1.4, focus='leo', motion='push', amt=1.8, roll=7),
     [mk(LEOC, speaks=None, expr='smirk', look='cam', keys=[[0.6, {'expr': 'tease'}]])], light='night')

# ---- the counter (morning): Rosie on the counter, swinging her legs, Finn's mug
RC = mk(ROS, mark='Kit_CounterSit', legs='sit_swing', pose='hold_cup', hold={'R': 'K_FinnMug'})
FC_P = [1.75, 3.72, 0]
FC = mk(FINN_DAY, pos=FC_P, rz=face(FC_P, [1.25, 4.6]), pose='idle')
shot('s042', C(26), W(26, 14), dict(on='rosie', frame='MS', az=-28, el=-10, lens=32, fstop=2.2, focus='rosie', motion=['crane_up', 'push']),
     [mk(RC, expr='neutral', look=[1.0, 3.2, 1.2], keys=[[1.2, {'pose': 'sip', 'expr': 'closed'}], [2.2, {'pose': 'hold_cup', 'expr': 'smile', 'look': 'finn'}]]),
      mk(FC, expr='stunned', look='rosie')])
shot('s043', W(26, 14), W(26, 20), dict(on='finn', frame='MCU', az=-40, lens=40, fstop=1.8, focus='finn', motion='push'),
     [mk(FC, expr='stunned', look='rosie'), mk(RC, expr='smile', look='finn')])
shot('s044', W(26, 20), W(26, 23), dict(pos=[1.62, 3.45, 0.55], target=[1.25, 4.25, 0.68], lens=30, fstop=2.0, focus=None, motion='truck_r'),
     [mk(RC, expr='smile', look='finn')])
shot('s045', W(26, 23), C(27), dict(on='rosie', frame='CU', az=-15, lens=55, fstop=1.6, focus='rosie', motion='push'),
     [mk(RC, pose='sip', expr='closed', look='finn', keys=[[1.3, {'pose': 'hold_cup', 'expr': 'cat'}]]), mk(FC, expr='stunned', look='rosie')])
shot('s046', C(27), C(28), dict(on='rosie', frame='MCU', az=-35, lens=40, fstop=1.8, focus='rosie', motion='truck_l'),
     [mk(RC, expr='tease', look='finn', speaks='R'), mk(FC, expr='deadpan', look='rosie')])
shot('s047', C(28), C(29), dict(on='finn', frame='MCU', az=-30, lens=45, fstop=1.8, focus='finn', motion='push'),
     [mk(FC, expr='deadpan', look='rosie', speaks='F', keys=[[1.6, {'expr': 'annoyed'}]]), mk(RC, expr='smile', look='finn')])
shot('s048', C(29), C(30), dict(on='rosie', frame='CU', az=10, lens=55, fstop=1.6, focus='rosie', motion='push'),
     [mk(RC, expr='neutral', look='finn', keys=[[0.3, {'expr': 'smile'}]]), mk(FC, expr='annoyed', look='rosie')])
shot('s049', C(30), C(31), dict(on='rosie', frame='CU', az=-12, el=-5, lens=55, fstop=1.6, focus='rosie', motion='push', amt=1.5),
     [mk(RC, expr='tease', look='finn', speaks='R'), mk(FC, expr='nervous', look='rosie')])
shot('s050', C(31), C(32), dict(on='finn', frame='CU', az=20, lens=55, fstop=1.6, focus='finn', motion='static', punch=[0.05, 1.25]),
     [mk(FC, expr='shock', pose='hands_up', look='rosie', speaks='F'), mk(RC, expr='tease', look='finn')])
shot('s051', C(32), C(33), dict(on='finn', frame='MS', az=-60, lens=35, fstop=2.0, focus='finn', motion='truck_r'),
     [mk(FC, expr='flustered', pose='hands_up', look='rosie', keys=[[0.3, {'pose': 'facepalm'}]]), mk(RC, expr='smirk', look='finn')])
shot('s052', C(33), C(34), dict(on='rosie', frame='CU', az=5, lens=60, fstop=1.6, focus='rosie', motion='push', amt=1.4),
     [mk(RC, expr='neutral', look='finn', keys=[[0.35, {'expr': 'smirk'}]]), mk(FC, expr='flustered', look='rosie')])
shot('s053', C(34), C(35), dict(on='rosie', frame='MCU', az=-20, lens=45, fstop=1.8, focus='rosie', motion='orbit_r'),
     [mk(RC, expr='tease', look='finn', speaks='R', keys=[[1.0, {'pose': 'sip', 'expr': 'closed'}]]), mk(FC, expr='flustered', look='rosie')])
# phone: "Your phone buzzes."  "It's Leo."  "You're welcome, bro."
PT = {'prop': 'PROP_Phone_Text', 'pos': [1.55, 2.62, 0.9], 'rz': 180}
shot('s054', C(35), C(36), dict(pos=[1.56, 2.86, 1.16], target=[1.55, 2.62, 0.9], lens=40, fstop=2.0, motion='push', amt=1.5),
     [], items=[dict(PT, buzz=[0.0, 1.2])])
shot('s055', C(36), C(37), dict(on='finn', frame='MCU', az=15, lens=45, fstop=1.8, focus='finn', motion='push'),
     [mk(FC, pose='phone_look', expr='curious', look=[1.6, 3.1, 0.95], hold={'R': 'PROP_Phone'}, keys=[[0.5, {'expr': 'deadpan'}]])])
shot('s056', C(37), C(38), dict(pos=[1.553, 2.72, 1.08], target=[1.55, 2.625, 0.9], lens=50, fstop=2.0, motion='push', amt=1.2, roll=3),
     [], items=[PT])
shot('s057', C(38), C(39), dict(on='finn', frame='CU', az=-10, el=-6, lens=55, fstop=1.6, focus='finn', motion='static', punch=[0.25, 1.2], roll=-8),
     [mk(FC, pose='phone_look', expr='angry', look=[1.6, 3.1, 0.95], hold={'R': 'PROP_Phone'})])

# ---- the bedroom rush
RS_P = [2.8, 3.95, 0]
SUIT = {'prop': 'PROP_Suitcase_Purple', 'pos': [3.2, 4.15, 0], 'rz': 15}
shot('s058', C(39), W(39, 5), dict(on='rosie', frame='MS', az=-20, lens=32, fstop=2.2, focus='rosie', motion=['truck_l', 'push']),
     [mk(ROS, pos=RS_P, rz=face(RS_P, FC_P), pose='relaxed', expr='happy', look='finn'), mk(FC, expr='neutral', look='rosie')], items=[SUIT])
shot('s059', W(39, 5), C(40), dict(on='rosie', frame='MCU', az=15, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(ROS, pos=RS_P, rz=face(RS_P, FC_P), pose='relaxed', expr='curious', look=[3.5, 2.5, 1.4], keys=[[0.7, {'look': 'finn', 'expr': 'smile'}]]),
      mk(FC, expr='neutral', look='rosie')], items=[SUIT])
FP_P = [3.0, 3.6, 0]
shot('s060', C(40), W(40, 5), dict(on='finn', frame='MS', az=-35, lens=35, fstop=2.0, focus='finn', motion='truck_r'),
     [mk(FINN_DAY, pos=FP_P, rz=face(FP_P, [7.0, 1.05]), pose='idle', expr='smile', look=[7.0, 1.05, 1.3],
         keys=[[0.25, {'pose': 'point'}]])])
shot('s061', W(40, 5), C(41), dict(on='finn', frame='CU', az=-15, lens=55, fstop=1.6, focus='finn', motion='static',
                                     punch=[rel(W(40, 8), W(40, 5)), 1.25], roll=6),
     [mk(FINN_DAY, pos=FP_P, rz=face(FP_P, [7.0, 1.05]), pose='point', expr='smile', look='cam',
         keys=[[rel(W(40, 7), W(40, 5)), {'expr': 'shock', 'pose': 'idle'}]])])
shot('s062', C(41), C(42), dict(pos=[10.25, 0.95, 1.25], target=[10.32, 0.42, 0.77], lens=40, fstop=2.0, motion='push', amt=2.0, roll=-6),
     [], hide=['B_DeskChair'], dust=70)
shot('s063', C(42), W(42, 5), dict(pos=[8.7, 0.45, 1.35], target=[7.1, 1.15, 1.05], lens=26, fstop=2.8, focus='finn', motion='truck_l'),
     [mk(FINN_DAY, pos=[5.6, 1.9, 0], rz=face([5.6, 1.9], [7.6, 1.05]), pose='arms_forward', expr='shock',
         walk=[[0.0, 1.05, [7.6, 1.05, 0]]], walk_turn=90)])
shot('s064', W(42, 5), C(43), dict(on='rosie', frame='MS', az=10, lens=35, fstop=2.0, focus='rosie', motion='push'),
     [mk(ROS, pos=[5.3, 2.3, 0], rz=face([5.3, 2.3], [7.0, 1.05]), pose='relaxed', expr='surprised', look=[7.0, 1.05, 1.2])],
     items=[{'prop': 'PROP_Suitcase_Purple', 'pos': [5.0, 2.55, 0], 'rz': 30}])
# at the bedroom door: Finn inside blocking it, Rosie outside
DR_P = [5.7, 2.2, 0]; DF_P = [6.62, 1.1, 0]
RD = mk(ROS, pos=DR_P, rz=face(DR_P, DF_P), pose='relaxed')
FD = mk(FINN_DAY, pos=DF_P, rz=face(DF_P, DR_P), pose='hands_up')
SUIT_D = {'prop': 'PROP_Suitcase_Purple', 'pos': [5.3, 2.5, 0], 'rz': 60}
shot('s065', C(43), C(44), dict(on='rosie', frame='MCU', az=30, lens=40, fstop=1.8, focus='rosie', motion='truck_r'),
     [mk(RD, expr='surprised', look='finn', speaks='R', keys=[[0.8, {'expr': 'curious'}]]), mk(FD, expr='nervous', look='rosie')], items=[SUIT_D], set_rot={'Door_Bed_Hinge': 0})
shot('s066', C(44), W(44, 4), dict(on='finn', frame='MCU', az=20, lens=45, fstop=1.8, focus='finn', motion='push'),
     [mk(FD, expr='nervous', look='rosie', speaks='F'), mk(RD, expr='curious', look='finn')], items=[SUIT_D], set_rot={'Door_Bed_Hinge': 0})
shot('s067', W(44, 4), C(45), dict(on='finn', frame='CU', az=-15, lens=55, fstop=1.6, focus='finn', motion='truck_l'),
     [mk(FD, expr='flustered', look='rosie', speaks='F'), mk(RD, expr='curious', look='finn')], set_rot={'Door_Bed_Hinge': 0})
shot('s068', C(45), C(46), dict(on='rosie', frame='CU', az=15, lens=55, fstop=1.6, focus='rosie', motion='push'),
     [mk(RD, expr='tease', look='finn', speaks='R', pose='arms_crossed'), mk(FD, expr='flustered', look='rosie')], set_rot={'Door_Bed_Hinge': 0})
shot('s069', C(46), C(47), dict(on='finn', frame='CU', az=10, lens=60, fstop=1.6, focus='finn', motion='static', punch=[0.05, 1.22]),
     [mk(FD, expr='grit', look='rosie', speaks='F'), mk(RD, expr='tease', look='finn', pose='arms_crossed')], set_rot={'Door_Bed_Hinge': 0})
shot('s070', C(47), C(48), dict(on='rosie', frame='CU', az=-10, el=-4, lens=55, fstop=1.6, focus='rosie', motion='push', amt=1.5),
     [mk(RD, expr='smirk', look='finn', speaks='R', pose='arms_crossed'), mk(FD, expr='grit', look='rosie')], set_rot={'Door_Bed_Hinge': 0})
shot('s071', C(48), C(49), dict(on='finn', frame='CU', az=-20, lens=60, fstop=1.6, focus='finn', motion='static', punch=[0.05, 1.25], roll=-7),
     [mk(FD, expr='flustered', look='rosie', speaks='F'), mk(RD, expr='smirk', look='finn', pose='arms_crossed')], set_rot={'Door_Bed_Hinge': 0})
shot('s072', C(49), C(50), dict(on='rosie', frame='MS', az=10, lens=35, fstop=2.0, focus='rosie', motion='truck_r'),
     [mk(RD, expr='laugh', look='finn', pose='hand_chest'), mk(FD, expr='flustered', look='rosie')], items=[SUIT_D], set_rot={'Door_Bed_Hinge': 0})
shot('s073', C(50), W(50, 2), dict(on='rosie', frame='MCU', az=-15, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(RD, expr='happy', look='finn', speaks='R', pose='hand_chest')], set_rot={'Door_Bed_Hinge': 0})
shot('s074', W(50, 2), C(51), dict(on='rosie', frame='MCU', az=-30, lens=40, fstop=1.8, focus='rosie', motion='truck_l'),
     [mk(RD, expr='tease', look='finn', speaks='R', keys=[[1.2, {'expr': 'wink'}]]), mk(FD, expr='flustered', look='rosie')], set_rot={'Door_Bed_Hinge': 0})
# grabbing the sketchbook
FK_P = [9.95, 1.05, 0]
shot('s075', C(51), W(51, 7), dict(on='finn', frame='MS', az=-40, lens=32, fstop=2.0, focus='finn', motion='truck_r', amt=1.3),
     [mk(FINN_DAY, pos=FK_P, rz=5, pose='arms_forward', expr='grit', look=[10.2, 0.45, 0.76],
         keys=[[0.6, {'pose': 'hug_book', 'expr': 'flustered', 'look': 'cam'}]], hold={'L': 'B_Sketchbook'})], hide=['B_DeskChair'])
shot('s076', W(51, 7), C(52), dict(on='finn', frame='MCU', az=25, lens=45, fstop=1.8, focus='finn', motion='push', focus_to=[1.4, 'rosie']),
     [mk(FINN_DAY, pos=FK_P, rz=150, pose='hug_book', expr='flustered', look=[7.6, 1.2, 1.3], hold={'L': 'B_Sketchbook'}),
      mk(ROS, pos=[7.7, 1.4, 0], rz=face([7.7, 1.4], FK_P), pose='relaxed', expr='curious', look='finn')], hide=['B_DeskChair'])
# Rosie looks around, sits on the bed and bounces
RB_P = [8.55, 2.0, 0]
shot('s077', C(52), W(52, 6), dict(on='rosie', frame='MS', az=10, lens=32, fstop=2.0, focus='rosie', motion='orbit_l', amt=1.5),
     [mk(ROS, pos=RB_P, rz=-30, pose='hands_back', expr='curious', look=[7.4, 3.8, 1.6],
         keys=[[0.8, {'look': [10.8, 3.8, 1.5], 'expr': 'happy'}], [1.5, {'look': [9.3, 4.9, 1.0]}]])])
SE = [9.35, 2.85, 0.53]
b0 = W(52, 6)
shot('s078', W(52, 6), C(53), dict(pos=[8.15, 1.15, 1.25], target=[9.3, 2.85, 0.75], lens=28, fstop=2.4, focus='rosie', motion='truck_r'),
     [mk(ROS, pos=SE, rz=0, legs='sit', pose='hands_lap', expr='happy', look='cam',
         keys=[[rel(W(52, 11), b0), {'pos': [SE[0], SE[1], SE[2] + 0.09]}], [rel(W(52, 11), b0) + 0.2, {'pos': SE}],
               [rel(W(52, 12), b0), {'pos': [SE[0], SE[1], SE[2] + 0.09], 'expr': 'laugh'}], [rel(W(52, 12), b0) + 0.2, {'pos': SE}]])])
RBED = mk(ROS, pos=SE, rz=0, legs='sit', pose='hands_lap')
FB_P = [8.9, 1.55, 0]
FB = mk(FINN_DAY, pos=FB_P, rz=face(FB_P, SE), pose='hug_book', hold={'L': 'B_Sketchbook'})
shot('s079', C(53), C(54), dict(on='rosie', frame='MCU', az=-15, lens=45, fstop=1.8, focus='rosie', motion='push'),
     [mk(RBED, expr='happy', look='finn', speaks='R', keys=[[0.6, {'expr': 'cat'}]]), mk(FB, expr='nervous', look='rosie')])
shot('s080', C(54), C(55), dict(on='finn', frame='MS', az=-20, lens=35, fstop=2.0, focus='finn', motion='truck_l'),
     [mk(FB, expr='nervous', look='rosie', speaks='F', keys=[[1.5, {'expr': 'blush'}]]), mk(RBED, expr='smile', look='finn')])
shot('s081', C(55), C(56), dict(on='rosie', frame='CU', az=8, lens=55, fstop=1.6, focus='rosie', motion='push'),
     [mk(RBED, expr='neutral', look=[9.0, 2.3, 0.9], keys=[[0.25, {'look': 'finn'}]]), mk(FB, expr='blush', look='rosie')])
shot('s082', C(56), C(57), dict(on='rosie', frame='CU', az=-8, lens=55, fstop=1.6, focus='rosie', motion='static', punch=[0.1, 1.12]),
     [mk(RBED, expr='curious', look='finn', speaks='R'), mk(FB, expr='blush', look='rosie')])
shot('s083', C(57), C(58), dict(on='finn', frame='MCU', az=20, lens=45, fstop=1.8, focus='finn', motion='push'),
     [mk(FB, expr='nervous', look='rosie', speaks='F', keys=[[0.6, {'pose': 'shrug'}]]), mk(RBED, expr='curious', look='finn')])
shot('s084', C(58), C(59), dict(on='rosie', frame='MS', az=30, lens=35, fstop=2.0, focus='rosie', motion='truck_r'),
     [mk(RBED, expr='tease', look='finn', speaks='R', keys=[[0.5, {'pose': 'pat'}], [1.8, {'pose': 'hands_lap'}]]), mk(FB, expr='nervous', look='rosie')])
shot('s085', C(59), C(60), dict(on='finn', frame='CU', az=0, lens=60, fstop=1.6, focus='finn', motion='push', amt=1.8),
     [mk(FB, expr='blank', look='rosie'), mk(RBED, expr='tease', look='finn')])
shot('s086', C(60), C(61), dict(on='rosie', frame='CU', az=0, lens=60, fstop=1.6, focus='rosie', motion='push', amt=1.8),
     [mk(RBED, expr='deadpan', look='finn'), mk(FB, expr='blank', look='rosie')])
shot('s087', C(61), C(62), dict(on='rosie', frame='CU', az=-18, el=-8, lens=50, fstop=1.6, focus='rosie', motion='push', amt=1.4),
     [mk(RBED, expr='smirk', look='finn', speaks='R', keys=[[1.6, {'expr': 'tease'}]]), mk(FB, expr='blank', look='rosie')])
shot('s088', C(62), C(63), dict(on='finn', frame='CU', az=15, lens=55, fstop=1.6, focus='finn', motion='static', punch=[0.05, 1.22]),
     [mk(FB, expr='angry', look='rosie', speaks='F', keys=[[0.6, {'expr': 'flustered'}]]), mk(RBED, expr='tease', look='finn')])
shot('s089', C(63), C(64), dict(on='rosie', frame='MS', az=15, lens=35, fstop=2.0, focus='rosie', motion='push'),
     [mk(RBED, expr='happy', look='finn', speaks='R', keys=[[1.2, {'expr': 'curious'}]]), mk(FB, expr='flustered', look='rosie')])
shot('s090', C(64), C(65), dict(on='finn', frame='MCU', az=-20, lens=45, fstop=1.8, focus='finn', motion='truck_r'),
     [mk(FB, expr='nervous', look='rosie', speaks='F'), mk(RBED, expr='curious', look='finn')])
shot('s091', C(65), C(66), dict(on='rosie', frame='CU', az=12, lens=55, fstop=1.6, focus='rosie', motion='static', punch=[0.5, 1.15]),
     [mk(RBED, expr='smirk', look='finn', speaks='R', keys=[[0.7, {'expr': 'wink'}]]), mk(FB, expr='nervous', look='rosie')])
# she claims the left side
LY = 0.74
RL_P = [8.85, 3.3, LY]
shot('s092', C(66), C(67), dict(pos=[9.15, 3.05, 2.5], target=[9.1, 4.0, 0.6], lens=24, fstop=3.5, motion='push', amt=1.2),
     [mk(ROS, pos=RL_P, rz=0, rx=-90, pose='lie', expr='cat', look=None, keys=[[1.0, {'expr': 'happy'}]])], dust=60)
shot('s093', C(67), C(68), dict(on='finn', frame='MCU', az=10, lens=45, fstop=1.8, focus='finn', motion='push', amt=1.3),
     [mk(FB, expr='blush', look=[8.9, 4.3, 0.8], keys=[[1.2, {'expr': 'dreamy'}]])])
shot('s094', C(68), C(69), dict(pos=[8.85, 3.75, 1.6], target=[8.85, 4.6, 0.8], lens=38, fstop=1.8, focus='rosie', motion='static',
                                  punch=[0.3, 1.25], roll=10),
     [mk(ROS, pos=RL_P, rz=0, rx=-90, pose='lie', expr='smirk', look='cam')])

# ---- that night in bed (Finn on the very edge)
NF_P = [8.62, 3.3, LY]; NR_P = [9.72, 3.3, LY]
NFIN = mk(FINN_DAY, pos=NF_P, rz=0, rx=-90, pose='lie_stiff')
NROS = mk(ROS, pos=NR_P, rz=0, rx=-90, pose='lie')
TOP = dict(pos=[9.15, 3.2, 2.55], target=[9.15, 4.05, 0.6], lens=22, fstop=4.0)
shot('s095', C(69), W(69, 11), dict(TOP, motion='push', amt=1.2), [mk(NFIN, expr='stunned', look=None), mk(NROS, expr='closed', look=None)], light='night')
FHC = dict(pos=[8.66, 4.0, 1.9], target=[8.64, 4.6, 0.8], lens=35, fstop=1.8, focus='finn')
RHC = dict(pos=[9.7, 4.0, 1.9], target=[9.72, 4.6, 0.8], lens=35, fstop=1.8, focus='rosie')
shot('s096', W(69, 11), W(69, 16), dict(FHC, motion='push'), [mk(NFIN, expr='blank', look=None), mk(NROS, expr='closed', look=None)], light='night')
shot('s097', W(69, 16), C(70), dict(FHC, motion='push', amt=1.6), [mk(NFIN, expr='nervous', look=None, keys=[[1.0, {'expr': 'flustered'}]]),
                                                               mk(NROS, expr='closed', look=None)], light='night')
shot('s098', C(70), C(71), dict(RHC, motion='truck_l'), [mk(NROS, expr='closed', look=None), mk(NFIN, expr='blank', look=None)], light='night')
shot('s099', C(71), C(72), dict(RHC, motion='push'), [mk(NROS, expr='closed', look=None, speaks='R', keys=[[0.2, {'expr': 'neutral', 'look': 'finn'}]]),
                                                     mk(NFIN, expr='blank', look=None)], light='night')
shot('s100', C(72), C(73), dict(FHC, motion='static', punch=[0.05, 1.15]), [mk(NFIN, expr='shock', look=None, speaks='F'), mk(NROS, expr='neutral', look='finn')],
     light='night')
shot('s101', C(73), C(74), dict(pos=[9.15, 3.55, 1.6], target=[9.2, 4.6, 0.8], lens=32, fstop=2.2, focus='rosie', motion='push'),
     [mk(NROS, expr='curious', look='finn', speaks='R'), mk(NFIN, expr='nervous', look=None)], light='night')
shot('s102', C(74), C(75), dict(FHC, motion='truck_r'), [mk(NFIN, expr='nervous', look=None, speaks='F'), mk(NROS, expr='curious', look='finn')], light='night')
HALF = [8.38, 3.3, LY]
shot('s103', C(75), C(76), dict(pos=[9.0, 1.75, 1.15], target=[8.8, 3.9, 0.62], lens=26, fstop=2.8, focus='rosie', motion='push'),
     [mk(NFIN, pos=HALF, expr='nervous', look=None), mk(NROS, expr='deadpan', look='finn', speaks='R')], light='night')
shot('s104', C(76), C(77), dict(FHC, pos=[8.42, 4.0, 1.9], target=[8.4, 4.6, 0.8], motion='push'),
     [mk(NFIN, pos=HALF, expr='flustered', look=None, speaks='F'), mk(NROS, expr='deadpan', look='finn')], light='night')
shot('s105', C(77), W(77, 2), dict(RHC, motion='push'), [mk(NROS, expr='laugh', look='finn'), mk(NFIN, pos=HALF, expr='flustered', look=None)], light='night')
g0 = W(77, 2)
shot('s106', W(77, 2), C(78), dict(TOP, pos=[9.0, 3.25, 2.45], lens=24, motion='push', amt=1.4),
     [mk(NROS, expr='happy', look='finn', keys=[[0.2, {'pose': 'reach_side'}], [rel(W(77, 6), g0) + 0.4, {'pose': 'lie'}]]),
      mk(NFIN, pos=HALF, expr='flustered', look=None,
         keys=[[rel(W(77, 6), g0), {'pos': HALF}], [rel(W(77, 6), g0) + 0.45, {'pos': [8.78, 3.3, LY], 'expr': 'shock'}]])], light='night')
CL = [8.78, 3.3, LY]
shot('s107', C(78), C(79), dict(RHC, pos=[9.55, 4.0, 1.9], target=[9.6, 4.6, 0.8], motion='push'),
     [mk(NROS, expr='smile', look='finn', speaks='R', keys=[[1.0, {'expr': 'closed'}]]), mk(NFIN, pos=CL, expr='shock', look=None)], light='night')
shot('s108', C(79), C(80), dict(FHC, pos=[8.8, 4.0, 1.9], target=[8.78, 4.6, 0.8], motion='push'),
     [mk(NFIN, pos=CL, expr='closed', look=None, keys=[[0.6, {'expr': 'smile'}]]), mk(NROS, expr='closed', look=None)], light='night')
shot('s109', C(80), C(81), dict(RHC, pos=[9.55, 4.0, 1.9], target=[9.6, 4.6, 0.8], motion='static', punch=[1.7, 1.18]),
     [mk(NROS, expr='closed', look=None, speaks='R', keys=[[0.3, {'expr': 'tease', 'look': 'finn'}]]), mk(NFIN, pos=CL, expr='smile', look=None)],
     light='night')
shot('s110', C(81), C(82), dict(TOP, pos=[9.0, 3.3, 2.5], target=[8.95, 4.1, 0.6], motion='push', amt=1.6),
     [mk(NFIN, pos=CL, expr='blank', look=None), mk(NROS, expr='closed', look=None)], light='night', dust=40)

json.dump(S, open(os.path.join(D, 'shots.json'), 'w', encoding='utf-8'), indent=1)
print(len(S), 'shots, %.1fs' % (S[-1]['t1'] - S[0]['t0']))
