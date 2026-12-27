"""Sizes and grips of The First Spot's props (used by the story and inside Blender)."""
SIZES = {n: dict(size=s) for n, s in dict(first_spot=(2.5, 2.5, 1.8), couch=(12, 4, 4.5), cake=(2.7, 2.7, 2.0), cake_left=(3, 3, .8), cake_plate=(1.6, 1.6, .7),
         breakfast=(2, 1.6, .9), dinner=(2, 1.6, .9), mailbox=(1.2, 1.7, 4.4), start_line=(1, 4, .05), sink=(4.5, 2.2, 3.5), sun_disc=(2, 2, 2),
         jar=(1.2, 1.2, 1.4), table=(3.9, 3.9, 2.9), chair=(2.1, 2.1, 4), closed_bible=(1.2, 1.6, .4), toy_sandwich=(1.4, 1.2, 1.1), toy_controller=(1.7, .9, .6),
         toy_trophy=(1.6, .9, 1.7), couch_tv=(6, 1, 5.5)).items()}
SIZES.update(
    toy_controller_h=dict(size=(1.7, .9, .6), hand=True, grip=(-0.75, 0.05, -2.0), hold_rot=(-55, 0, 0)),
    bible=dict(size=(1.9, 1.4, .3), hand=True, grip=(-0.75, 0.35, -1.95), hold_rot=(-60, 0, 0)),
    lunch_tray=dict(size=(1.9, 1.35, .6), hand=True, grip=(-0.75, 0.3, -1.95), hold_rot=(-90, 0, 0)),
    cake_plate_h=dict(size=(1.6, 1.6, .7), hand=True, grip=(0, .3, -1.95), hold_rot=(-90, 0, 0)),
    ball_hip=dict(size=(1.1, 1.1, 1.1), hand=True, grip=(-0.25, .55, -1.7), hold_rot=(0, 0, 0)),
    plate=dict(size=(1.6, 1.6, .1)),
    spelling_test=dict(size=(1.5, .05, 1.95), hand=True, grip=(-0.1, 0.35, -2.1), hold_rot=(-90, 0, 0)),
)


def register():
    import propinfo
    propinfo.PROPS.update(SIZES)
    propinfo.HAND.update(k for k, v in SIZES.items() if v.get("hand"))
