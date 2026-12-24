# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plain colours of all vehicles. They share one material 'parts' and one 1024 x 1024 picture (tex.py parts), so a vehicle costs few draw calls.
Lower half of the picture: tyre; above it both rims and a drawn wheel for far away; top strip: one column per colour, clean at its foot, dusty at its top."""
PAL = dict(      # linear colour, roughness, metallic (1 on black: no reflection at all, as deep in a gap)
    gap=((.008, .008, .008), .9, 1), trim=((.022, .022, .0225), .6, 0), black=((.009, .009, .010), .4, 0), gloss=((.006, .006, .007), .10, 0), rubber=((.010, .010, .010), .55, 0), frit=((.006, .006, .006), .4, 0),
    bezel=((.02, .02, .021), .25, 0), reflector=((.86, .86, .87), .10, 1), chrome=((.74, .74, .75), .12, 1), mirror=((.80, .82, .83), .03, 1), steel=((.58, .58, .57), .34, .6), exhaust=((.30, .28, .26), .42, 1), disc=((.30, .29, .28), .32, 1), caliper=((.12, .12, .12), .6, .3), barrel=((.022, .022, .022), .6, .2), cap=((.30, .30, .305), .35, .7),
    amber=((.62, .20, .02), .2, 0), red_in=((.40, .004, .005), .25, 0), red_far=((.17, .003, .004), .12, 0), bulb=((.80, .82, .84), .10, .3), glass_far=((.050, .057, .061), .06, 0), white_plain=((.70, .70, .68), .35, 0),
    trim_in=((.075, .075, .078), .75, 0), lining=((.34, .33, .31), .9, 0), cloth=((.12, .125, .135), .92, 0), belt=((.018, .018, .019), .65, 0), under=((.014, .013, .012), .92, 1), housing=((.58, .58, .59), .30, .85),
    polished=((.74, .73, .71), .13, .9), lip=((.20, .20, .20), .42, .6), red_glow=((.60, .012, .014), .16, .75))
CLEAN = {'gap', 'mirror', 'reflector', 'bezel', 'amber', 'housing', 'red_in', 'bulb', 'trim_in', 'lining', 'cloth', 'belt', 'frit', 'disc', 'cap', 'barrel', 'caliper', 'glass_far', 'polished', 'red_glow'}      # inside, behind glass or turning: no road dust by height
REGION = dict(tyre=(0, 0, 1, .5), alloy=(0, .5, .40625, .40625), alloy_front=(.40625, .5, .40625, .40625), wheel_far=(.8125, .5, .1875, .1875), lamp_far=(.8125, .6953125, .1875, .078125), slats=(.8125, .78125, .1875, .109375))      # u, v, width, height
def cell(name): return (list(PAL).index(name) + .5) / 32, .918, .985      # u, v of the clean end, v of the dusty end
