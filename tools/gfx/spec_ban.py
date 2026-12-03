# animated banners (v1.1): tiles shared between frames -> job on first frame, letter OAMs of other frames move as one word
TN = lambda n: f'Scn/Scene/SceneTestNg{n}_LZ.bin'
PAL = {}; PB = {}
BIG = ['T20', 'T18', 'T16', 'T14', 'T13', 'T12']
def J(c, text, **o):
    o.setdefault('font', BIG); o.setdefault('bg', 0); o.setdefault('color', 1); o.setdefault('outline', 2); o.setdefault('ow', 2)
    return ('cell', 'Obj_down.NCGR', 'Obj_down.NCER', c, text, o)
JOBS = {
 TN(95): [J(9, 'ВСІ 5', region=(-9, 53, 100, 88), align='r', dx=-1, group=range(10, 15)), J(15, 'ШКОДА', group=range(16, 22))],
 TN(133): [J(2, 'Ще', region=(-50, -68, 5, -39), font=['T18', 'T16', 'T14'], align='r', dx=-9, ow=1, skip=(16, 18)),
           J(2, '!', region=(17, -68, 49, -39), font=['T18', 'T16'], align='l', dx=8, ow=1),
           J(8, 'ЧАС ВИЙШОВ', region=(-70, -72, 78, -33), alloams=True, group=range(9, 15)),
           J(15, ['ПЕРЕМОГА!', 'ПЕРЕМОГА'], region=(-40, -72, 48, -33), alloams=True, spacing=-1, ow=1, font=['T17', 'T16', 'T15', 'T14', 'T13'], group=range(16, 20)),
           J(20, 'НІ', region=(-34, -72, 28, -33), group=range(21, 25))],
 TN(134): [J(2, 'Добре', align='r', dx=-1, group=range(3, 7)), J(7, 'Ніііі', alloams=True, bg=3, region=(-42, 3, 26, 40), group=range(8, 12))],
}
M2 = 'Scn/Scene/SceneMap2_LZ.bin'
JOBS[M2] = [('cell', 'Obj_down.NCGR', 'Obj_down.NCER', 27, t, dict(font=f, bg=0, color=1, outline=2, ring2=3, ow=1, region=(x0, -15, x1, 13), clear=(x0 - 1, -16, x1 + 1, 15), margin=1, alloams=True, center='region'))
            for t, f, x0, x1 in (('Т', ['T20', 'T18', 'T16'], -51, -30), ('И', ['T20', 'T18', 'T16'], -19, 2), ('Ц', ['T20', 'T18', 'T16'], 13, 34), ('Ь', ['T20', 'T18', 'T16', 'T14'], 49, 62))]
JOBS['Scn/Scene/SceneMiiNews_LZ.bin'] = [('cell', 'Obj_up.NCGR', 'Obj_up.NCER', 12, 'Новини Mii', dict(font=['10', '08'], region=(80, -29, 140, -18), jpfill=True, color=1, outline=-1, alloams=True, maxw=60, center='region'))]
JOBS[TN(105)] = [('cell', 'Obj_down.NCGR', 'Obj_down.NCER', 2, 'НА ПАЛЬЧИКУ', dict(font=['08'], region=(52, 4, 120, 13), jpfill=True, color=1, outline=-1, alloams=True, maxw=66, center='region', dy=-1))]
# map: breaking-news banner (JP only in EN patch)
JOBS[M2] += [('cell', 'Obj_down.NCGR', 'Obj_down.NCER', _c, ['ТЕРМІНОВІ НОВИНИ', 'ТЕРМІНОВО!'],
                 dict(font=['T13', 'T12', 'T11'], region=(-48, -92, 47, -69), oams=[0, 1, 2, 3, 4, 5], ow=1, color=1, outline=5, center='region')) for _c in (33, 34, 35, 36)]
