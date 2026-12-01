"""Server-side copy of what docs/assets/app.js draws into <main id="app">.

generate_entity_pages.py writes this markup into the front page, season,
question and team pages, so the survey content is in the HTML before any
JavaScript runs. app.js still replaces it with the identical markup once the
data loads (and adds the trend chart), so the page looks the same either way.

Every function mirrors the app.js function of the same name. If you change the
markup in app.js, change it here too. Stdlib only.
"""
import math

FACE_BASE = 'https://jsierrahoopshype.github.io/nba-headshots/players/headshots/'
TEAM_IDS = {'ATL': 1610612737, 'BOS': 1610612738, 'CLE': 1610612739, 'NOP': 1610612740,
            'CHI': 1610612741, 'DAL': 1610612742, 'DEN': 1610612743, 'GSW': 1610612744,
            'HOU': 1610612745, 'LAC': 1610612746, 'LAL': 1610612747, 'MIA': 1610612748,
            'MIL': 1610612749, 'MIN': 1610612750, 'BKN': 1610612751, 'NYK': 1610612752,
            'ORL': 1610612753, 'IND': 1610612754, 'PHI': 1610612755, 'PHX': 1610612756,
            'POR': 1610612757, 'SAC': 1610612758, 'SAS': 1610612759, 'OKC': 1610612760,
            'TOR': 1610612761, 'UTA': 1610612762, 'MEM': 1610612763, 'WAS': 1610612764,
            'DET': 1610612765, 'CHA': 1610612766}
KIND_DIR = {'player': 'players', 'coach': 'coaches', 'team': 'teams'}
SEC_ORDER = ['Players', 'Defense', 'Coaches', 'Rookies & International Players', 'Offseason Moves',
             'Predictions', 'Miscellaneous', 'Kia Season Preview', '']
CROWN = ('<svg class="crown" width="13" height="13" viewBox="0 0 24 24" fill="currentColor" '
         'aria-label="winner"><path d="M3 8l4.5 4L12 5l4.5 7L21 8l-1.5 11h-15L3 8z"/></svg>')
Q_PRIORITY = ['nba-finals', 'if-you-were-starting-a-franchise-today-and-could-sign-any-player-in',
              'mvp', 'best-point-guard', 'best-shooting-guard', 'best-small-forward',
              'best-power-forward', 'best-center', 'rookie-of-the-year', 'eastern-conference-winner',
              'western-conference-winner', 'breakout-player', 'best-international-player-in-nba',
              'final-shot', 'coach-best-offense', 'coach-best-defensive-schemes',
              'most-improved-team', 'best-overall-offseason-moves']


def esc(s):
    s = '' if s is None else str(s)
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
             .replace('"', '&quot;').replace("'", '&#39;'))


def num(x):
    """A number as JavaScript's String(x) prints it (45.0 -> '45')."""
    if isinstance(x, float) and x.is_integer():
        return str(int(x))
    return repr(x) if isinstance(x, float) else str(x)


def q_prio(slug):
    return Q_PRIORITY.index(slug) if slug in Q_PRIORITY else 99


class Renderer:
    def __init__(self, root, face, slugmap, ix):
        self.R = root
        self.face = face          # nba id (str) -> face-fill stem
        self.sm = slugmap
        self.ix = ix

    # ------------------------------------------------------------ utils
    def ent_url(self, kind, slug):
        return self.R + KIND_DIR[kind] + '/' + slug + '.html'

    def q_url(self, slug):
        return self.R + 'questions/' + slug + '.html'

    def s_url(self, season):
        return self.R + 'seasons/' + season + '.html'

    @staticmethod
    def fmt_pct(pct, ps):
        if pct is None:
            return '<span class="est">—</span>'
        v = num(math.floor(pct * 10 + 0.5) / 10) + '%'     # Math.round(pct*10)/10
        return '<span class="est">≈</span>' + v if ps == 'inferred one-vote share' else v

    def avatar(self, kind, name, nba_id=None, team_id=None, lg=False):
        if kind == 'player' and nba_id:
            stem = self.face.get(str(nba_id))
            if not stem:
                return ''
            return ('<span class="avatar face' + (' lg' if lg else '') + '"><img loading="lazy" src="' +
                    FACE_BASE + ('face-fill-320/' if lg else 'face-fill/') + stem + '.webp" alt="" ' +
                    'onerror="this.parentNode.remove()"></span>')
        src = None
        if kind == 'team' and team_id:
            src = 'https://cdn.nba.com/logos/nba/' + str(team_id) + '/global/L/logo.svg'
        if not src:
            return ''
        cls = 'avatar' + (' lg' if lg else '') + (' team' if kind == 'team' else '')
        return ('<span class="' + cls + '"><img loading="lazy" src="' + src + '" alt="" ' +
                'onerror="this.parentNode.style.display=\'none\'"></span>')

    @staticmethod
    def kind_of(key):
        if not key:
            return None
        if key[0] == 'p' and len(key) > 1 and key[1].isdigit():
            return 'player'
        return {'x-': 'player', 'c-': 'coach', 't-': 'team'}.get(key[:2])

    @staticmethod
    def nba_id_of(key):
        return int(key[1:]) if key and key[0] == 'p' and len(key) > 1 and key[1].isdigit() else None

    def key_avatar(self, key, name, lg=False):
        kind = self.kind_of(key)
        return self.avatar(kind or 'player', name, nba_id=self.nba_id_of(key) if kind == 'player' else None,
                           team_id=TEAM_IDS.get((key or '')[2:]) if kind == 'team' else None, lg=lg)

    def who(self, key, text, affil):
        kind = self.kind_of(key)
        disp = self.sm['entDisp']
        name = disp[key] if key and key in disp else text
        av = ''
        if kind and self.sm['entSlug'].get(key):
            av = self.key_avatar(key, name)
            nm = ('<a class="nm" href="' + self.ent_url(kind, self.sm['entSlug'][key]) + '">' +
                  esc(text) + '</a>')
        else:
            nm = '<span class="nm">' + esc(text) + '</span>'
        sub = ' <span class="sub">' + esc(affil) + '</span>' if affil else ''
        return '<span class="who">' + av + '<span>' + nm + sub + '</span></span>'

    def ans_row(self, a, max_pct):
        w = max(2, a['pct'] / max_pct * 100) if a['pct'] is not None and max_pct else 0
        stack = not a['e'] and len(a['t']) > 45
        win = a['rank'] == 1 and a['rt'] == 'r'
        cls = 'ans' + (' w1' if win else '') + (' arv' if a['rt'] == 'v' else '') + (' stack' if stack else '')
        return ('<div class="' + cls + '">' + self.who(a['e'], a['t'], a.get('affil')) +
                (CROWN if win else '') +
                '<span class="barwrap"><span class="bar" style="width:' + num(w) + '%"></span></span>' +
                '<span class="pct">' + self.fmt_pct(a['pct'], a.get('ps')) + '</span></div>')

    def answers_block(self, answers, show_n=5):
        max_pct = 0
        for a in answers:
            if a['pct'] is not None and a['pct'] > max_pct:
                max_pct = a['pct']
        head = ''.join(self.ans_row(a, max_pct) for a in answers[:show_n])
        rest = answers[show_n:]
        if not rest:
            return '<div>' + head + '</div>'
        n = str(len(answers))
        return ('<div>' + head + '<div class="restwrap" hidden>' +
                ''.join(self.ans_row(a, max_pct) for a in rest) + '</div>' +
                '<button class="more-btn" onclick="var w=this.previousElementSibling;w.hidden=!w.hidden;' +
                "this.textContent=w.hidden?'Show all " + n + " answers':'Show fewer';\">" +
                'Show all ' + n + ' answers</button></div>')

    def winner_timeline(self, d):
        cells = []
        for b in d['seasons']:
            tops = [a for a in b['answers'] if a['rank'] == 1]
            if not tops:
                continue
            a = tops[0]
            kind = self.kind_of(a['e'])
            name = self.sm['entDisp'].get(a['e'], a['t']) if a['e'] else a['t']
            av = self.key_avatar(a['e'], name)
            label = esc(a['t']) + (' +' + str(len(tops) - 1) if len(tops) > 1 else '')
            inner = ('<div class="cell">' + av + '<div class="s">' + b['season'] + '</div>' +
                     '<div class="n">' + label + '</div>' +
                     '<div class="p">' + (num(a['pct']) + '%' if a['pct'] is not None else '') + '</div></div>')
            slug = self.sm['entSlug'].get(a['e']) if a['e'] else None
            href = self.ent_url(kind, slug) if kind and slug else self.s_url(b['season'])
            cells.append('<a class="yr" href="' + href + '">' + inner + '</a>')
        return '<div class="timeline">' + ''.join(cells) + '</div>'

    # ------------------------------------------------------------ pages
    def home(self, h):
        ix = self.ix

        def box(title, kicker, head_cols, rows, more_href, more_label=None):
            return ('<div class="box"><div class="box-head"><span class="t">' + title + '</span>' +
                    '<span class="kicker">' + kicker + '</span></div>' +
                    '<table class="mtab"><thead><tr>' + head_cols + '</tr></thead><tbody>' + rows +
                    '</tbody></table>' +
                    ('<a class="see-all" href="' + more_href + '">' + (more_label or 'See full ranking →') +
                     '</a>' if more_href else '') + '</div>')

        def who_cell(kind, name, slug, nba_id=None, team_id=None):
            return ('<td><a class="who-cell" href="' + self.ent_url(kind, slug) + '">' +
                    self.avatar(kind, name, nba_id=nba_id, team_id=team_id) +
                    '<span>' + esc(name) + '</span></a></td>')

        def prow(i, e, c1, c2):
            return ('<tr><td class="rk">' + str(i + 1) + '</td>' +
                    who_cell('player', e['name'], e['slug'], nba_id=e.get('nbaId')) +
                    '<td class="num">' + str(c1) + '</td><td class="num hi">' + str(c2) + '</td></tr>')

        boxes = []
        boxes.append(box('Most survey mentions', 'ALL QUESTIONS, 2002-03 → ' + h['latestSeason'],
                         '<th></th><th>Player</th><th class="num">Wins</th><th class="num hi">Mentions ▾</th>',
                         ''.join(prow(i, e, e['wins'], e['mentions']) for i, e in enumerate(h['topPlayers'][:10])),
                         self.R + 'players.html'))
        by_wins = sorted(ix['entities']['players'], key=lambda e: -e['wins'])
        boxes.append(box('No. 1 finish kings', 'TIMES PICKED FIRST IN ANY QUESTION',
                         '<th></th><th>Player</th><th class="num">Mentions</th><th class="num hi">Wins ▾</th>',
                         ''.join(prow(i, e, e['mentions'], e['wins']) for i, e in enumerate(by_wins[:10])),
                         self.R + 'players.html'))
        srows = []
        for i, s in enumerate(h['streaks'][:10]):
            href = self.ent_url(s['kind'], s['slug']) if s.get('kind') and s.get('slug') else self.q_url(s['qslug'])
            srows.append('<tr><td class="rk">' + str(i + 1) + '</td><td><a href="' + href + '">' + esc(s['who']) +
                         '<span class="sub">' + esc(s['q']) + '</span></a></td><td class="num hi">' +
                         str(s['len']) + '</td></tr>')
        boxes.append(box('Longest winning streaks', 'SAME QUESTION, CONSECUTIVE SEASONS',
                         '<th></th><th>Who</th><th class="num hi">Years ▾</th>', ''.join(srows),
                         self.R + 'questions.html', 'Browse all questions →'))
        brides = [e for e in ix['entities']['players'] if e['wins'] == 0][:10]
        boxes.append(box('Never voted No. 1', 'MOST MENTIONS WITHOUT A SINGLE WIN',
                         '<th></th><th>Player</th><th class="num">Questions</th><th class="num hi">Mentions ▾</th>',
                         ''.join(prow(i, e, e['nQ'], e['mentions']) for i, e in enumerate(brides)),
                         self.R + 'players.html'))
        boxes.append(box('Coach mention kings', 'ALL COACH QUESTIONS',
                         '<th></th><th>Coach</th><th class="num">Wins</th><th class="num hi">Mentions ▾</th>',
                         ''.join('<tr><td class="rk">' + str(i + 1) + '</td>' +
                                 who_cell('coach', e['name'], e['slug']) +
                                 '<td class="num">' + str(e['wins']) + '</td><td class="num hi">' +
                                 str(e['mentions']) + '</td></tr>'
                                 for i, e in enumerate(h['topCoaches'][:10])),
                         self.R + 'coaches.html'))
        boxes.append(box('Team answer leaders', 'PREDICTIONS & TEAM QUESTIONS',
                         '<th></th><th>Team</th><th class="num">Wins</th><th class="num hi">Mentions ▾</th>',
                         ''.join('<tr><td class="rk">' + str(i + 1) + '</td>' +
                                 who_cell('team', e['name'], e['slug'], team_id=e['nbaTeamId']) +
                                 '<td class="num">' + str(e['wins']) + '</td><td class="num hi">' +
                                 str(e['mentions']) + '</td></tr>'
                                 for i, e in enumerate(ix['entities']['teams'][:10])),
                         self.R + 'teams.html'))

        by_sec = {}
        for w in h['latestWinners']:
            by_sec.setdefault(w['section'], []).append(w)
        win_html = ''
        for sec in SEC_ORDER:
            if sec not in by_sec:
                continue
            win_html += '<div class="sec-tag">' + (sec or 'Survey') + '</div><div class="wins-grid">'
            for w in by_sec[sec]:
                a = w['top'][0]
                kind = self.kind_of(a['e'])
                name = self.sm['entDisp'].get(a['e'], a['t']) if a['e'] else a['t']
                av = self.key_avatar(a['e'], name)
                more = ' <span class="note-flag">tie</span>' if len(w['top']) > 1 else ''
                # the winner's name goes to the winner's own page when there is one
                slug = self.sm['entSlug'].get(a['e']) if a['e'] else None
                href = self.ent_url(kind, slug) if kind and slug else self.q_url(w['slug'])
                win_html += ('<div class="card win-card">' + av +
                             '<div><div class="q"><a href="' + self.q_url(w['slug']) + '">' + esc(w['q']) +
                             '</a></div><a class="nm" href="' + href + '">' + esc(a['t']) + more +
                             '</a></div><div class="pc">' +
                             (num(a['pct']) + '%' if a['pct'] is not None else '') + '</div></div>')
            win_html += '</div>'
        return ('<div class="box-grid" style="margin-top:10px">' + ''.join(boxes) + '</div>' +
                '<div class="section-hed">The ' + h['latestSeason'] + ' survey <span class="count">winners of all ' +
                str(len(h['latestWinners'])) + ' questions</span></div>' + win_html +
                '<p class="fineprint">Data: NBA.com annual GM Survey (2002-03 to ' + h['latestSeason'] +
                '). Percentages as reported by NBA.com; ≈ marks vote shares inferred from “others receiving '
                'votes”. GMs cannot vote for their own team or personnel in most categories.</p>')

    def season(self, d):
        by_sec = {}
        for q in d['questions']:
            by_sec.setdefault(q['section'], []).append(q)
        out = ''
        for sec in SEC_ORDER:
            if sec not in by_sec:
                continue
            if sec:
                out += ('<div class="section-hed">' + esc(sec) + ' <span class="count">' +
                        str(len(by_sec[sec])) + ' questions</span></div>')
            for q in by_sec[sec]:
                src = ('<span class="src-link"> · <a href="' + esc(q['source']) +
                       '" target="_blank" rel="noopener">NBA.com</a></span>' if q['source'] else '')
                orig = ('<span class="note-flag" title="Original wording">as asked: “' + esc(q['original']) +
                        '”</span>' if q['original'] else '')
                out += ('<div class="card q-card"><h3><a href="' + self.q_url(q['slug']) + '">' + esc(q['text']) +
                        '</a></h3><div class="q-note">' + str(len(q['answers'])) + ' answers' + src + ' ' + orig +
                        '</div>' + self.answers_block(q['answers'], 5) + '</div>')
        out += ('<div class="section-hed">More seasons</div><div class="pill-grid">' +
                ''.join('<a href="' + self.s_url(s) + '">' + s + '</a>'
                        for s in reversed(self.ix['seasons']) if s != d['season']) + '</div>')
        return ('<div class="crumbs"><a href="' + self.R + 'index.html">Home</a> › <a href="' + self.R +
                'seasons.html">Seasons</a> › ' + d['season'] + '</div>' +
                '<h1 class="page-title">' + d['season'] + ' GM Survey</h1>' +
                '<p class="page-sub">' + str(len(d['questions'])) +
                ' questions. Winners marked with a crown; ≈ marks inferred one-vote shares.</p>' + out)

    def question(self, d):
        S = d['seasons']
        span = (S[0]['season'] + ' – ' + S[-1]['season'] + ' · ' + str(len(S)) + ' seasons'
                if len(S) > 1 else 'asked in ' + S[0]['season'])
        out = ('<div class="crumbs"><a href="' + self.R + 'index.html">Home</a> › <a href="' + self.R +
               'questions.html">Questions</a></div>' +
               '<h1 class="page-title" style="font-size:clamp(24px,3.6vw,36px);text-transform:none;'
               'font-family:var(--body);font-weight:700">' + esc(d['text']) + '</h1>' +
               '<p class="page-sub">' + span + '</p><div id="chartslot"></div>')
        if len(S) > 1:
            pod = {}
            for b in S:
                for a in b['answers']:
                    if a['rt'] != 'r' or a['rank'] > 3:
                        continue
                    k = a['e'] or ('txt:' + a['t'])
                    if k not in pod:
                        pod[k] = {'e': a['e'], 'c': [0, 0, 0],
                                  'name': self.sm['entDisp'].get(a['e'], a['t']) if a['e'] else a['t']}
                    pod[k]['c'][a['rank'] - 1] += 1
            pod_list = sorted(pod.values(), key=lambda p: (-p['c'][0], -p['c'][1], -p['c'][2]))[:8]
            if pod_list:
                rows = []
                for i, p in enumerate(pod_list):
                    kind = self.kind_of(p['e'])
                    slug = self.sm['entSlug'].get(p['e']) if p['e'] else None
                    if kind and slug:
                        who = ('<a class="who-cell" href="' + self.ent_url(kind, slug) + '">' +
                               self.key_avatar(p['e'], p['name']) + '<span>' + esc(p['name']) + '</span></a>')
                    else:
                        who = '<span class="who-cell">' + esc(p['name']) + '</span>'
                    c = p['c']
                    rows.append('<tr><td class="rk">' + str(i + 1) + '</td><td>' + who + '</td>' +
                                '<td class="num hi">' + (str(c[0]) if c[0] else '') + '</td><td class="num">' +
                                (str(c[1]) if c[1] else '–') + '</td><td class="num">' +
                                (str(c[2]) if c[2] else '–') + '</td></tr>')
                out += ('<div class="section-hed">Podium count</div><div class="box" style="margin-bottom:6px">' +
                        '<table class="mtab"><thead><tr><th></th><th>Who</th>' +
                        '<th class="num hi">1st ▾</th><th class="num">2nd</th><th class="num">3rd</th></tr></thead><tbody>' +
                        ''.join(rows) + '</tbody></table></div>')
            out += '<div class="section-hed">Winner by season</div>' + self.winner_timeline(d)
        out += '<div class="section-hed">Season by season</div>'
        for b in reversed(S):
            src = ('<span class="src-link"> · <a href="' + esc(b['source']) +
                   '" target="_blank" rel="noopener">NBA.com</a></span>' if b['source'] else '')
            orig = ' <span class="note-flag">as asked: “' + esc(b['original']) + '”</span>' if b['original'] else ''
            out += ('<div class="card q-card"><h3><a href="' + self.s_url(b['season']) + '">' + b['season'] +
                    '</a></h3><div class="q-note">' + str(len(b['answers'])) + ' answers' + src + orig + '</div>' +
                    self.answers_block(b['answers'], 5) + '</div>')
        n = len(S)
        rel = [q for q in self.ix['questions'] if q['slug'] != d['slug'] and q['type'] == d['type']]
        rel = sorted(rel, key=lambda q: (abs(q['nSeasons'] - n), q_prio(q['slug'])))[:8]
        if rel:
            cards = []
            for q in rel:
                meta = (str(q['nSeasons']) + (' seasons' if q['nSeasons'] > 1 else ' season') +
                        (' · Most wins: ' + q['topWinner']['t'] if q.get('topWinner') else ''))
                cards.append('<a class="rel-card" href="' + self.q_url(q['slug']) + '"><span><span class="nm">' +
                             esc(q['text']) + '</span><br><span class="meta">' + esc(meta) + '</span></span></a>')
            out += '<div class="section-hed">More questions</div><div class="rel-grid">' + ''.join(cards) + '</div>'
        return out

    def hist_blocks(self, rows, open_n):
        by_q, order = {}, []
        for r in rows:
            if r['q'] not in by_q:
                by_q[r['q']] = []
                order.append(r['q'])
            by_q[r['q']].append(r)
        order = sorted(order, key=lambda q: -len(by_q[q]))
        out = []
        for qi, q in enumerate(order):
            rs = sorted(by_q[q], key=lambda r: -r['endYear'])
            wins = sum(1 for r in rs if r['rank'] == 1)
            max_pct = 0
            for r in rs:
                if r['pct'] is not None and r['pct'] > max_pct:
                    max_pct = r['pct']
            inner = ''
            for r in rs:
                w = max(2, r['pct'] / max_pct * 100) if r['pct'] is not None and max_pct else 0
                inner += ('<div class="hist-row"><a class="ssn" href="' + self.s_url(r['season']) + '">' +
                          r['season'] + '</a>' + '<span class="rk' + (' r1' if r['rank'] == 1 and r['rt'] == 'r' else '') +
                          '">#' + str(r['rank']) + '</span>' +
                          '<span class="barwrap"><span class="bar" style="width:' + num(w) + '%"></span></span>' +
                          '<span class="pv">' + self.fmt_pct(r['pct'], r.get('ps')) + '</span></div>')
            out.append('<details class="hist-block"' + (' open' if qi < open_n else '') + '><summary>' +
                       '<svg class="chev" width="12" height="12" viewBox="0 0 24 24" fill="currentColor">'
                       '<path d="M8 5l8 7-8 7z"/></svg>' +
                       '<a href="' + self.q_url(rs[0]['slug']) + '">' + esc(q) + '</a>' +
                       '<span class="n">' + str(len(rs)) + ' seasons' + (' · ' + str(wins) + ' wins' if wins else '') +
                       '</span></summary><div class="rows">' + inner + '</div></details>')
        return ''.join(out)

    def related(self, kind, self_key):
        lst = self.ix['entities'][{'player': 'players', 'coach': 'coaches', 'team': 'teams'}[kind]]
        idx = next((i for i, e in enumerate(lst) if e['k'] == self_key), -1)
        start = max(0, idx - 4)
        picks = [e for e in lst[start:start + 10] if e['k'] != self_key][:8]
        if not picks:
            return ''
        title = {'player': 'More players', 'coach': 'More coaches', 'team': 'More teams'}[kind]
        return ('<div class="section-hed">' + title + ' <span class="count">by survey mentions</span></div>' +
                '<div class="rel-grid">' + ''.join(
                    '<a class="rel-card" href="' + self.ent_url(kind, e['slug']) + '">' +
                    self.avatar(kind, e['name'], nba_id=e.get('nbaId') if kind == 'player' else None,
                                team_id=e.get('nbaTeamId') if kind == 'team' else None) +
                    '<span><span class="nm">' + esc(e['name']) + '</span><br><span class="meta">' +
                    str(e['mentions']) + ' mentions · ' + str(e['wins']) + ' wins</span></span></a>'
                    for e in picks) + '</div>')

    def team(self, d):
        av = self.avatar('team', d['name'], team_id=d['nbaTeamId'], lg=True)
        crumbs = ('<div class="crumbs"><a href="' + self.R + 'index.html">Home</a> › <a href="' + self.R +
                  'teams.html">Teams</a> › ' + esc(d['name']) + '</div>')
        sub = []
        if d.get('first'):
            sub.append('In GM Surveys ' + d['first'] + ' – ' + d['last'])
        if d.get('eraNames') and len(d['eraNames']) > 1:
            sub.append('as ' + ', '.join(d['eraNames']))
        out = (crumbs + '<div class="ent-head">' + av + '<div class="titles"><h1 class="page-title">' +
               esc(d['name']) + '</h1>' + '<div class="sub">' + ' · '.join(sub) + '</div></div></div>')
        out += ('<div class="tiles">' +
                '<div class="tile"><div class="v">' + str(d['mentions']) + '</div><div class="l">Mentions</div></div>' +
                '<div class="tile"><div class="v">' + str(d['wins']) + '</div><div class="l">No. 1 finishes</div></div>' +
                '<div class="tile"><div class="v">' + str(d['nQ']) + '</div><div class="l">Questions</div></div>' +
                ('<div class="tile"><div class="v">' + str(int(d['last'][:4]) - int(d['first'][:4]) + 1) +
                 '</div><div class="l">Year span</div></div>' if d.get('first') else '') + '</div>')
        by_who, order = {}, []
        mv = d.get('memberVotes') or []
        for m in mv:
            if m['e'] not in by_who:
                by_who[m['e']] = {'name': m['name'], 'kind': m['kind'], 'slug': m['slug'], 'rows': []}
                order.append(m['e'])
            by_who[m['e']]['rows'].append(m)
        order = sorted(order, key=lambda k: -len(by_who[k]['rows']))
        faces = [k for k in order if by_who[k]['kind'] == 'player'][:6]
        if faces:
            out += ('<div class="section-hed">Faces of the franchise <span class="count">most GM Survey votes '
                    'while here</span></div><div class="face-grid">')
            for k in faces:
                e = by_who[k]
                wins = sum(1 for r in e['rows'] if r['rank'] == 1)
                out += ('<a class="face-card" href="' + self.ent_url(e['kind'], e['slug']) + '">' +
                        self.avatar('player', e['name'], nba_id=self.nba_id_of(k), lg=True) +
                        '<span class="nm">' + esc(e['name']) + '</span>' +
                        '<span class="meta">' + str(len(e['rows'])) + ' mentions · ' + str(wins) + ' wins</span></a>')
            out += '</div>'
        if d.get('rows'):
            out += ('<div class="section-hed">Team answers <span class="count">' + str(len(d['rows'])) +
                    ' results</span></div>' + self.hist_blocks(d['rows'], 9999))
        if order:
            out += ('<div class="section-hed">Votes received while with the team <span class="count">' +
                    str(len(mv)) + ' results · ' + str(len(order)) + ' people</span></div><div class="card list-card">')

            def mrow(k, i):
                e = by_who[k]
                wins = sum(1 for r in e['rows'] if r['rank'] == 1)
                return ('<a class="ent-row" href="' + self.ent_url(e['kind'], e['slug']) + '">' +
                        '<span class="rankn">' + str(i + 1) + '</span>' +
                        self.avatar(e['kind'], e['name'], nba_id=self.nba_id_of(k) if e['kind'] == 'player' else None) +
                        '<span><span class="nm">' + esc(e['name']) + '</span><br><span class="meta">' +
                        ('coach · ' if e['kind'] == 'coach' else '') + str(wins) + ' wins while here</span></span>' +
                        '<span class="right"><span class="big">' + str(len(e['rows'])) +
                        '</span><br><span class="meta">mentions</span></span></a>')
            TOPM = 25
            out += ''.join(mrow(k, i) for i, k in enumerate(order[:TOPM]))
            if len(order) > TOPM:
                out += ('<div class="restwrap" hidden>' +
                        ''.join(mrow(k, i + TOPM) for i, k in enumerate(order[TOPM:])) + '</div>')
            out += '</div>'
            if len(order) > TOPM:
                n = str(len(order))
                out += ('<button class="more-btn" style="margin-top:10px" onclick="var w=this.previousElementSibling'
                        ".querySelector('.restwrap');w.hidden=!w.hidden;this.textContent=w.hidden?'Show all " + n +
                        "':'Show top 25'\">Show all " + n + '</button>')
        out += self.related('team', d['k'])
        return out
