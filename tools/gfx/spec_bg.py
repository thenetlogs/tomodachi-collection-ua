PAL = {}
JOBS = {}
RK = 'Scn/Scene/SceneRanking_LZ.bin'
JOBS[RK] = {}
for n, t in {'popularity': 'Рейтинг популярності', 'moteMan': 'Популярні хлопці', 'moteWoman': 'Популярні дівчата',
             'favorite': 'Улюбленці', 'affinityFriend': 'Найкращі друзі', 'affinityLover': 'Найкращі пари', 'condition': 'Найкраща форма'}.items():
    JOBS[RK][(f'Fw_{n}.NCGR', f'Fw_{n}.NSCR')] = [((56, 33, 200, 46), t, {'font': '08'})]
JOBS['Scn/Scene/SceneRightJob2_LZ.bin'] = {('BG_down.NCGR', 'BG_down.NSCR'): [((12, 12, 61, 23), ['Результат', 'Підсумок'], {'font': '08'})]}
AL = 'Scn/Scene/SceneAlbum_LZ.bin'
JOBS[AL] = {}
for n, t in {'costume': 'Альбом/одягу', 'food': 'Альбом/їжі', 'interior': "Альбом/інтер'єру", 'item': 'Альбом/речей', 'souvenir': 'Альбом/цінностей'}.items():
    pal = 'BG_souvenior.NCLR' if n == 'souvenir' else f'BG_{n}.NCLR'
    PAL[(AL, f'BG_{n}.NCGR')] = pal
    JOBS[AL][(f'BG_{n}.NCGR', f'BG_{n}.NSCR')] = [((5, 8, 70, 34), [t], {'album': True, 'pal': pal, 'align': 'l', 'font': '10', 'lsp': 3, 'dx': 4, 'dy': 1})]
T = lambda n: f'Scn/Scene/SceneTestNg{n}_LZ.bin'
J = lambda **k: dict({'jp': True, 'font': '08'}, **k)
for n, sc, b, t in [(100, 'BG_frame0.NSCR', (98, 22, 165, 32), 'Гіпноз'), (107, 'BG_frame.NSCR', (72, 23, 167, 33), 'Почухай спинку'),
                    (110, 'BG_frame.NSCR', (60, 22, 188, 33), 'Пишемо попою'), (116, 'BG_frame.NSCR', (88, 31, 192, 41), 'Спогади з подорожей'),
                    (119, 'BG_frame.NSCR', (93, 22, 162, 33), 'Комар'), (125, 'BG_frame.NSCR', (94, 30, 170, 40), 'Карти'),
                    (133, 'BG_frame.NSCR', (32, 25, 224, 36), 'Раз, два, три — завмри!'), (134, 'BG_frame.NSCR', (87, 22, 177, 33), 'Знайди пару'),
                    (95, 'BG_frame.NSCR', (70, 22, 170, 33), 'Вікторина силуетів')]:
    JOBS.setdefault(T(n), {})[('BG_up.NCGR', sc)] = [(b, t, J())]
JOBS[T(117)] = {('BG_up.NCGR', 'BG_frame.NSCR'): [((100, 32, 200, 46), 'Дивись туди!', J()), ((42, 35, 77, 44), ['Базово'], dict(font='10'))],
                ('BG_up.NCGR', 'BG_frame2.NSCR'): [((100, 32, 200, 46), 'Дивись туди!', J()), ((40, 35, 80, 44), ['Стандарт', 'Станд.'], dict(font='10'))]}
JOBS[T(136)] = {('BG_down.NCGR', 'Window_shop.NSCR'): [((194, 70, 207, 78), '¥', dict(font='08', align='r'))]}
# shop list: yen in the wallet box (4 frames) and in the "how many" dialog price field
SL = 'Scn/List/List_ShopList_LZ.bin'
JOBS[SL] = {('BG_list.NCGR', f'BG_S{n}_frame.NSCR'): [((104, 168, 119, 175), '¥', {'font': '08', 'align': 'r'})] for n in ('costume', 'food', 'item', 'reform')}
JOBS[SL][('BG_list.NCGR', 'Window_shop.NSCR')] = [((200, 64, 207, 79), '¥', {'font': '10'})]
# title screen: логотип «ТОМОДАЧІ / КОЛЕКШН» як на обкладинці + рядок про переклад (рядок (c) Nintendo нижче лишаємо)
JOBS['Scn/Map/SceneMap2WndTitle_LZ.bin'] = {('Fw_title.NCGR', 'Fw_title.NSCR'): [((48, 38, 207, 135), [], {'logo': 'assets/title_logo_ua.png', 'at': (57, 58), 'pal': 'Fw_title.NCLR', 'bank': 2, 'fill': 12, 'fill1': 15}),
    ((5, 156, 140, 176), ['Укр. переклад: thenetlogs/Не для продажу чи оренди.', 'Укр. переклад: thenetlogs/Не для продажу.'], {'font': '08', 'align': 'l', 'outline': 'auto', 'lsp': 1})]}
