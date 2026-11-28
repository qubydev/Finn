# Blonde boy's hair: solid cap + petal locks (exec'd from blonde_boy.py)
#   Hair_Back: sides + back   Hair_Bangs: front swoops   Hair_Temple: temple sweeps (hidden under the hood)
use('lib/hair.py')

# ---- Hair_Back: sides + back (fluffy, tips flick outward like flames) --------------
b = MeshBuf()
LOCKS = []   # (ctrl, w, flick, lift, wpeak, tp)   -- paths always flow down/out, tips stay sharp
# back: lower layer to the nape
for az_c, ln_ in ((146, -22), (163, -29), (180, -32), (-163, -30), (-146, -21)):
    sg = 1 if az_c > 0 else -1
    LOCKS.append(([(az_c * 0.93, 85), (az_c, 50), (az_c, 14), (az_c + 2 * sg, ln_)],
                  0.155, 0.018, 0.006, 0.40, 0.90))
# back: upper layer (shorter, sits on top -> layered lines)
for az_c, ln_ in ((154, -8), (172, -12), (-172, -14), (-154, -7)):
    sg = 1 if az_c > 0 else -1
    LOCKS.append(([(az_c * 0.95, 86), (az_c, 52), (az_c + 2 * sg, 22), (az_c + 5 * sg, ln_)],
                  0.135, 0.022, 0.018, 0.40, 0.90))
for sg in (1, -1):
    j = 1 if sg > 0 else -1.5      # small asymmetry
    m = lambda c: [(a_ * sg, e_) for (a_, e_) in c]
    # lower side locks: lie on the side volume, short sharp tips past the edge
    LOCKS.append((m([(62, 84), (76, 52), (86, 22), (92, 0), (97, -15 + j)]), 0.165, 0.012, 0.010, 0.40, 0.88))
    LOCKS.append((m([(88, 84), (104, 50), (114, 20), (122, -2), (130, -16)]), 0.175, 0.040, 0.010, 0.40, 0.88))
    LOCKS.append((m([(114, 82), (127, 48), (135, 18), (141, -6), (148, -21 + j)]), 0.165, 0.030, 0.008, 0.40, 0.90))
    # upper side locks: shorter, layered on top
    LOCKS.append((m([(60, 86), (74, 62), (84, 40), (91, 21 + j)]), 0.150, 0.016, 0.024, 0.40, 0.88))
    LOCKS.append((m([(90, 86), (106, 60), (116, 38), (123, 19)]), 0.150, 0.016, 0.022, 0.40, 0.88))
for ctrl, w, fl, lf, wp, tp_ in LOCKS:
    petal(b, ctrl, w=w, th=0.040, lift=lf + 0.004, flick=fl, wpeak=wp, tp=tp_, fl_start=0.45,
          inner=0.22, bulge=0.60, cup=0.03)
objs['Hair_Back'] = build_obj("Hair_Back", b.v, b.f, ['hair'], b.fm)
flush_lk('Hair_Back')

# ---- Hair_Bangs: swept toward the character's right (viewer's left) ---------------------
b = MeshBuf()
BANGS = [
    # under layer: guarantees the forehead is fully covered
    ([(22, 72), (23, 42), (22, 14)], 0.125, 0.004, 0.018),
    ([(-6, 74), (-8, 44), (-10, 14)], 0.125, 0.004, 0.018),
    ([(-32, 70), (-37, 42), (-41, 14)], 0.120, 0.004, 0.020),
    ([(46, 68), (46, 40), (45, 14)], 0.115, 0.004, 0.022),
    # main swoops (draw order = layering, later = on top)
    ([(-44, 70), (-58, 46), (-67, 20), (-63, -8)], 0.110, 0.012, 0.026),   # right temple frame
    ([(66, 68), (64, 42), (61, 16), (53, -7)], 0.110, 0.012, 0.026),       # left temple frame
    ([(-14, 78), (-30, 52), (-48, 26), (-62, 5)], 0.122, 0.014, 0.020),
    ([(52, 74), (46, 46), (38, 22), (29, 5)], 0.118, 0.014, 0.016),
    ([(4, 80), (-10, 54), (-29, 27), (-43, 8)], 0.128, 0.016, 0.016),
    ([(18, 80), (10, 52), (-7, 24), (-21, 5)], 0.128, 0.018, 0.014),
    ([(34, 78), (30, 48), (18, 18), (7, -5)], 0.124, 0.020, 0.013),       # long centre lock
]
# temple sweeps: big locks sweeping outward over the upper sides (front-facing spikes)
TEMPLE = [
    ([(-12, 82), (-34, 64), (-54, 46), (-70, 30), (-82, 16)], 0.135, 0.030, 0.014),
    ([(30, 82), (46, 64), (61, 47), (73, 32), (82, 20)], 0.120, 0.026, 0.012),
]
for ctrl, w, lf, to in BANGS:
    petal(b, ctrl, w=w, th=0.036, lift=lf, tip_off=to, cup=0.03, inner=0.14)
objs['Hair_Bangs'] = build_obj("Hair_Bangs", b.v, b.f, ['hair'], b.fm)
flush_lk('Hair_Bangs')
b = MeshBuf()
for ctrl, w, lf, fl in TEMPLE:
    petal(b, ctrl, w=w, th=0.040, lift=lf, flick=fl, wpeak=0.36, tp=0.92, fl_start=0.40,
          cup=0.03, inner=0.18)
objs['Hair_Temple'] = build_obj("Hair_Temple", b.v, b.f, ['hair'], b.fm)
flush_lk('Hair_Temple')

finish_hair(('Hair_Base', 'Hair_Back', 'Hair_Bangs', 'Hair_Temple'))
