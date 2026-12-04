PAL = {'Scn/Scene/SceneMiiEdit2_LZ.bin': 'Obj_down.NCLR'}
PB = {}
FONT = '10'
E2 = 'Scn/Scene/SceneMiiEdit2_LZ.bin'
JOBS = {
 E2: [
  ('cell', 'Profile.NCGR', 'Profile.NCER', 0, 'Прізв.*', {'spacing': -1, 'maxw': 40}),
  ('cell', 'Profile.NCGR', 'Profile.NCER', 2, "Ім'я*"),
  ('cell', 'Profile.NCGR', 'Profile.NCER', 4, 'Кров'),
  ('cell', 'Profile.NCGR', 'Profile.NCER', 6, 'Рік'),
  ('cell', 'Profile.NCGR', 'Profile.NCER', 8, 'Рік*'),
  ('cell', 'Profile.NCGR', 'Profile.NCER', 10, 'Прізвисько*', {'maxw': 70}),
  ('cell', 'Profile.NCGR', 'Profile.NCER', 12, 'Колір'),
  ('cell', 'Profile.NCGR', 'Profile.NCER', 14, 'Стать*', {'spacing': -1, 'maxw': 40}),
  ('cell', 'Profile.NCGR', 'Profile.NCER', 16, 'Дата'),
  ('cell', 'Profile.NCGR', 'Profile.NCER', 18, 'Дата*'),
  ('cell', 'Profile.NCGR', 'Profile.NCER', 20, 'Автор'),
  ('cell', 'Profile.NCGR', 'Profile.NCER', 22, 'Хто це для тебе'),
  ('cell', 'Profile.NCGR', 'Profile.NCER', 95, "* Обов'язкові поля"),
 ]}
def R(*b): return {'region': b}
JOBS[E2] += [
  ('cell', 'Obj_down.NCGR', 'Obj_down.NCER', 108, 'Готово'),
  ('cell', 'Voice.NCGR', 'Voice.NCER', 24, 'Базові', dict(R(-70, -68, -12, -60), align='l')),
  ('cell', 'Voice.NCGR', 'Voice.NCER', 24, 'Випадкові', dict(R(-70, -28, -12, -20), align='l')),
  ('cell', 'Voice.NCGR', 'Voice.NCER', 24, 'Власні', dict(R(-70, 12, -12, 20), align='l')),
  ('cell', 'Voice.NCGR', 'Voice.NCER', 25, 'Висота', dict(R(-90, -83, -53, -75), align='r')),
  ('cell', 'Voice.NCGR', 'Voice.NCER', 25, 'Темп', dict(R(-90, -59, -53, -49), align='r')),
  ('cell', 'Voice.NCGR', 'Voice.NCER', 25, 'Тембр', dict(R(-84, -35, -53, -27), align='r')),
  ('cell', 'Voice.NCGR', 'Voice.NCER', 25, 'Тон', dict(R(-91, -11, -53, -3), align='r')),
  ('cell', 'Voice.NCGR', 'Voice.NCER', 25, 'Акцент', dict(R(-96, 13, -53, 21), align='r')),
  ('cell', 'Voice.NCGR', 'Voice.NCER', 25, 'Інтонація', dict(R(-121, 37, -53, 45), align='r')),
]
for c, (t, l, r) in {2: ('Рухи', 'Повільно', 'Жваво'), 3: ('Мова', "М'яко", 'Прямо'), 4: ('Міміка', 'Скупа', 'Жива'),
                     5: ('Мислення', 'Песим.', 'Оптим.'), 6: ('Загалом', 'Дивно', 'Звично')}.items():
    JOBS[E2] += [
      ('cell', 'Character.NCGR', 'Character.NCER', c, t, dict(R(-40, -18, 40, -8), center='oam')),
      ('cell', 'Character.NCGR', 'Character.NCER', c, l, dict(R(-110, -5, -63, 5), align='r', font='08')),
      ('cell', 'Character.NCGR', 'Character.NCER', c, r, dict(R(62, -5, 110, 5), align='l', dx=1, font='08')),
    ]

# ---- lists ----
PERS = [('Тихоня',), ('Уважний', 'Уважн.'), ('Прямий',), ('Рішучий', 'Рішуч.'),
        ('Скромний', 'Скромн.', 'Скром.'), ('Точний',), ('Моторний', 'Мотор.'), ('Завзятий', 'Завзят.', 'Завз.'),
        ('Лагідний', 'Лагід.'), ('Повільний', 'Повільн.', 'Повіл.'), ('Гамірний', 'Гамірн.', 'Гамір.'), ('Палкий',),
        ('Ніжний',), ('Привітний', 'Привітн.', 'Привіт.'), ('Зірковий', 'Зірк.'), ('Шалений', 'Шален.')]
def mii_list(arc, cer='Obj_Mii_list.NCER'):
    J = [('cell', 'Obj_list.NCGR', cer, c, ['Інші', 'Інш.']) for c in (23, 24)]
    for k, alts in enumerate(PERS):
        J.append(('cell', 'Obj_list.NCGR', cer, 26 + 2 * k, list(alts), {'bg': 0, 'two': True}))
    J += [('cell', 'Obj_list.NCGR', cer, 85, 'Чоловіки'), ('cell', 'Obj_list.NCGR', cer, 86, 'Чоловіки'),
          ('cell', 'Obj_list.NCGR', cer, 87, 'Жінки', {'font': '08'}), ('cell', 'Obj_list.NCGR', cer, 88, 'Жінки', {'font': '08'}),
          ('cell', 'Obj_list.NCGR', cer, 127, ['Сорт.', 'Сорт']), ('cell', 'Obj_list.NCGR', cer, 128, ['Сорт.', 'Сорт'])]
    return J
for a in ('List_MiiList', 'List_RightJobList', 'List_TushinList', 'List_WriteSongList'):
    JOBS[f'Scn/List/{a}_LZ.bin'] = mii_list(a)
FOOD = [(['Японська', 'Япон.', 'Яп.'], {'region': (0, -5, 22, 5), 'center': 'diff'}), (['Європ.', 'Євр.'], {'region': (0, -5, 22, 5), 'center': 'diff'}), (['Десерт', 'Дес.'], {'region': (-4, -5, 22, 5), 'center': 'region', 'align': 'l', 'dx': 3, 'maxw': 23}), (['Напої', 'Пиття', 'Пит.'], {'region': (-4, -5, 22, 5), 'center': 'region', 'align': 'l', 'dx': 3, 'maxw': 23})]
def cats(cer, first, labels):
    J = []
    for k, t in enumerate(labels):
        t, o = t if isinstance(t, tuple) else (t, {'maxuse': 4})
        for v in (0, 1): J.append(('cell', 'Obj_list.NCGR', cer, first + 2 * k + v, t, o))
    return J
ALB = [['Цінності', 'Цінн.'], ['Їжа'], ['Одяг'], ["Інтер'єр", 'Інтер.'], (['Речі'], {'region': (-8, -5, 7, 5), 'center': 'diff', 'maxuse': 4})]
for a in ('List_AlbumList', 'List_TushinItemList'):
    JOBS[f'Scn/List/{a}_LZ.bin'] = cats('Obj_TushinEtc_list.NCER', 18, FOOD) + cats('Obj_TushinEtc_list.NCER', 37, ALB)
for a in ('List_ChangeRoomList', 'List_TouchList'):
    JOBS[f'Scn/List/{a}_LZ.bin'] = cats('Obj_Touch_list.NCER', 18, FOOD) + cats('Obj_Touch_list.NCER', 37, ALB[1:])
JOBS['Scn/List/List_ShopList_LZ.bin'] = cats('Obj_Shop_list.NCER', 28, FOOD) + [('cell', 'Obj_list.NCGR', 'Obj_Shop_list.NCER', 48, ['¥'], {'font': '08', 'maxw': 14, 'align': 'r'})]

# ---- scenes batch 1 ----
S = lambda n: f'Scn/Scene/{n}_LZ.bin'
def box(x0, y0, x1, y1, **k): return dict(region=(x0, y0, x1, y1), center='diff', **k)
JOBS[S('SceneMap2')] = [('cell', 'Obj_down.NCGR', 'Obj_down.NCER', 32, ['¥'], {'font': '08', 'maxw': 14, 'align': 'r'})]
FL = []
for c in range(0, 8, 2):
    FL += [('cell', 'Obj_up.NCGR', 'OBJ_up.NCER', c, 'Профіль', box(16, -90, 64, -80)),
           ('cell', 'Obj_up.NCGR', 'OBJ_up.NCER', c, ['Гортати', 'Далі'], box(88, -81, 122, -71, font='08')),
           ('cell', 'Obj_up.NCGR', 'OBJ_up.NCER', c, "Ім'я", box(8, -69, 28, -60, font='08', maxw=21)),
           ('cell', 'Obj_up.NCGR', 'OBJ_up.NCER', c, 'р.', box(40, -3, 50, 5, font='08')),
           ('cell', 'Obj_up.NCGR', 'OBJ_up.NCER', c, ['Вдача', 'Риса'], box(8, 12, 28, 22, font='08', maxw=21)),
           ('cell', 'Obj_up.NCGR', 'OBJ_up.NCER', c, ['Автор'], box(8, 59, 38, 69, font='08')),
           ('cell', 'Obj_up.NCGR', 'OBJ_up.NCER', c + 1, 'Стосунки', box(16, -90, 64, -79)),
           ('cell', 'Obj_up.NCGR', 'OBJ_up.NCER', c + 1, ['Гортати', 'Далі'], box(88, -81, 122, -71, font='08'))]
JOBS[S('SceneFriendList')] = FL
JOBS[S('SceneMiiNews')] = [('cell', 'Obj_down.NCGR', 'Obj_down.NCER', c, 'Далі') for c in (7, 8)]
JOBS[S('SceneMiiTouch')] = [
    ('cell', 'Obj_down.NCGR', 'Obj_down.NCER', 30, ['¥'], {'font': '08', 'maxw': 14, 'align': 'r'}),
    ('cell', 'Obj_down.NCGR', 'Obj_down.NCER', 31, ['Мелодія', 'Мелод.'], box(-84, -82, -50, -73, font='08', align='l')),
    ('cell', 'Obj_down.NCGR', 'Obj_down.NCER', 40, ['Список']), ('cell', 'Obj_down.NCGR', 'Obj_down.NCER', 41, ['Список']),
    ('cell', 'Obj_up.NCGR', 'Obj_up.NCER', 27, ['Пара'], {'font': '08'}),
    ('cell', 'Obj_up.NCGR', 'Obj_up.NCER', 28, ['Подружжя', 'Шлюб'], {'font': '08'}),
    ('cell', 'Obj_up.NCGR', 'Obj_up.NCER', 29, ['Подружжя', 'Шлюб'], {'font': '08'}),
    ('cell', 'Obj_up.NCGR', 'Obj_up.NCER', 30, ['Задоволення', 'Задоволеність', 'Радість'], {'font': '08'}),
    ('cell', 'Obj_up.NCGR', 'Obj_up.NCER', 31, ['Пригніченість', 'Смуток'], {'font': '08'}),
    ('cell', 'Obj_up.NCGR', 'Obj_up.NCER', 32, ['Найулюбл.', 'Улюбл.'], box(-124, -46, -92, -36, font='08', align='l', color=8, bg=5, outline=-1, dx=1)),
    ('cell', 'Obj_up.NCGR', 'Obj_up.NCER', 32, ['Ситість', 'Голод'], box(4, -46, 40, -36, font='08', align='l', dx=1)),
    ('cell', 'Obj_up.NCGR', 'Obj_up.NCER', 32, ['Любе'], box(-123, -10, -100, 0, font='08', align='l', color=8, bg=2)),
    ('cell', 'Obj_up.NCGR', 'Obj_up.NCER', 32, ['Друзі'], box(4, 10, 31, 22, font='08', align='l', color=8, bg=2, outline=-1, dx=1, oams=[10])),
    ('cell', 'Obj_up.NCGR', 'Obj_up.NCER', 32, ['Нелюбе'], box(-123, 62, -88, 72, font='08', align='l', color=8, bg=2, outline=-1)),
    ('cell', 'Obj_up.NCGR', 'Obj_up.NCER', 86, ['Гортати'], box(64, -91, 118, -80, font='08', align='l')),
    ('cell', 'Obj_up.NCGR', 'Obj_up.NCER', 87, ['Гортати'], box(64, -91, 118, -80, font='08', align='l')),
]

# ---- scenes batch 2 ----
JOBS[S('SceneOption')] = [('cell', 'Obj_down.NCGR', 'Obj_down.NCER', 27, 'ДП', {'color': 8, 'outline': 1}), ('cell', 'Obj_down.NCGR', 'Obj_down.NCER', 28, 'ПП', {'color': 8, 'outline': 1})]
JOBS[S('SceneShop')] = [('cell', 'Obj_up.NCGR', 'Obj_up.NCER', 4, ['Акція!!', 'Акція!'], box(-123, 50, -89, 60))]
VOTE = {15: ('Карі', 'Рамен'), 18: ('Море', 'Гори'), 19: ('Окуляри', 'Лінзи'), 20: (['Навчання', 'Уроки'], 'Сон')}
JOBS[S('SceneVote')] = []
for c, (l, r) in VOTE.items():
    JOBS[S('SceneVote')] += [('cell', 'Obj_up.NCGR', 'Obj_up.NCER', c, l, box(2, -3, 42, 52, erase={7, 10, 12, 13, 14}, color=14, outline=-1, font=['12', '10', '08'])),
                             ('cell', 'Obj_up.NCGR', 'Obj_up.NCER', c, r, box(46, -3, 90, 52, erase={7, 10, 12, 13, 14}, color=14, outline=-1, font=['12', '10', '08']))]
JOBS[S('SceneWriteSong')] = [('cell', 'OBJ_down.NCGR', 'OBJ_down.NCER', 25, ['Змінено', 'Змін.'], box(*b, font='08')) for b in ((-90, -47, -65, -38), (2, -47, 27, -38), (-90, -20, -65, -11))] + \
    [('cell', 'OBJ_down.NCGR', 'OBJ_down.NCER', c, ['Змінено', 'Змін.'], box(-44, -15, -19, -6, font='08')) for c in (34, 35)]

# ---- minigames ----
TN = lambda n: f'Scn/Scene/SceneTestNg{n}_LZ.bin'
PLACES = [['Кіото'], ['Іспанія'], ['Таїланд'], ['Франція'], ['Шанхай'], ['Гонконг'], ['Окінава'], ['Гаваї'], ['Італія']]
JOBS[TN(116)] = []
for cg, ce, title in (('Obj_up.NCGR', 'Obj_up.NCER', ['Відпустка']), ('Obj_up_hm.NCGR', 'Obj_up_hm.NCER', ['Медовий місяць', 'Медовий/місяць'])):
    JOBS[TN(116)].append(('cell', cg, ce, 5, title, {'font': ['12', '10'], 'two': True, 'maxw': 150}))
    for k, p in enumerate(PLACES):
        JOBS[TN(116)].append(('cell', cg, ce, 6 + k, p, {'font': ['12', '10', '08'], 'two': True, 'maxw': 46}))
JOBS[TN(117)] = [('cell', 'Obj_down.NCGR', 'Obj_down.NCER', 19, ['Дивись туди!', 'Дивись туди'], box(-62, -12, 62, 10, font=['12', '10'], two=True, maxw=124))]
JOBS[TN(129)] = [('cell', 'Obj_down.NCGR', 'Obj_down.NCER', 19, ['Стерти'], {'font': '08', 'maxw': 30}),
                 ('cell', 'Obj_down.NCGR', 'Obj_down.NCER', 20, ['Стерти'], {'font': '08', 'maxw': 30})]

# shop list: per-row yen sprite and wallet OBJ
JOBS['Scn/List/List_ShopList_LZ.bin'] = JOBS.get('Scn/List/List_ShopList_LZ.bin', []) + [
    ('cell', 'Obj_list.NCGR', 'Obj_Shop_list.NCER', 46, '¥', {'font': '08', 'outline': -1, 'color': 1, 'bg': 0, 'alloams': True, 'region': (-4, -4, 3, 3)})]
