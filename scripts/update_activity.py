#!/usr/bin/env python3
"""Fetch a real GitHub calendar and render an original contribution garden."""
import argparse
import datetime as dt
from html import escape
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import sys
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
LEVELS = {name: i for i, name in enumerate(('NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE'))}
QUERY = '''query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}'''


def request(url, token=None, payload=None):
    headers = {'User-Agent': 'Ylong-Profile-Garden/1.0', 'Accept': 'application/vnd.github+json' if payload else 'text/html'}
    if token: headers['Authorization'] = 'Bearer ' + token
    if payload: headers['Content-Type'] = 'application/json'
    body = json.dumps(payload).encode('utf-8') if payload else None
    with urlopen(Request(url, data=body, headers=headers), timeout=30) as response:
        return response.read().decode('utf-8')


def parse_count(text):
    if re.search(r'\bNo contributions\b', text, re.I): return 0
    match = re.search(r'\b([\d,]+)\s+contributions?\b', text, re.I)
    return int(match.group(1).replace(',', '')) if match else None


class ContributionParser(HTMLParser):
    """GitHub td/tool-tip calendar, with legacy rect support."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.cells, self.ids, self.tips = {}, {}, {}
        self.target, self.buffer = None, []

    def handle_starttag(self, tag, attributes):
        a = dict(attributes)
        if tag in ('td', 'rect') and a.get('data-date'):
            try:
                date, level = a['data-date'], int(a['data-level'])
                dt.date.fromisoformat(date)
                if not 0 <= level <= 4: return
            except (KeyError, ValueError): return
            value = a.get('data-count')
            count = int(value) if value and value.isdigit() else parse_count(a.get('aria-label', ''))
            self.cells[date] = {'date': date, 'count': count, 'level': level}
            if a.get('id'): self.ids[a['id']] = date
        if tag == 'tool-tip': self.target, self.buffer = a.get('for'), []

    def handle_data(self, value):
        if self.target is not None: self.buffer.append(value)

    def handle_endtag(self, tag):
        if tag == 'tool-tip' and self.target is not None:
            self.tips[self.target] = ''.join(self.buffer)
            self.target, self.buffer = None, []

    def result(self, start, end):
        for target, tip in self.tips.items():
            date, count = self.ids.get(target), parse_count(tip)
            if date and count is not None: self.cells[date]['count'] = count
        days = [self.cells[date] for date in sorted(self.cells) if start <= date <= end]
        if not days: raise ValueError('No recognizable GitHub calendar days.')
        return days


def calendar_dates(start, end):
    a, b = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    return [(a + dt.timedelta(days=i)).isoformat() for i in range((b-a).days+1)]


def validate_days(days, start, end):
    actual = []
    for day in days:
        date, count, level = day['date'], day.get('count'), day['level']
        dt.date.fromisoformat(date)
        if type(level) is not int or not 0 <= level <= 4: raise ValueError('Invalid calendar intensity.')
        if count is not None and (type(count) is not int or count < 0): raise ValueError('Invalid contribution count.')
        actual.append(date)
    if actual != calendar_dates(start, end):
        raise ValueError('Calendar incomplete, duplicated, or out of order; missing dates are not zero contributions.')


def parse_graphql(document, start, end):
    if document.get('errors'): raise ValueError('GitHub GraphQL returned an error.')
    try:
        calendar = document['data']['user']['contributionsCollection']['contributionCalendar']
        days = sorted([{'date': day['date'], 'count': day['contributionCount'], 'level': LEVELS[day['contributionLevel']]}
                       for week in calendar['weeks'] for day in week['contributionDays'] if start <= day['date'] <= end], key=lambda d: d['date'])
        validate_days(days, start, end)
        return days
    except (KeyError, TypeError) as exc: raise ValueError('Unexpected GraphQL response.') from exc


def empty_snapshot(username):
    return dict(schema_version=1, username=username, status='unavailable', source=None, period=None, fetched_at=None, total_contributions=None, days=[])


def validate_snapshot(snapshot, username):
    if snapshot.get('schema_version') != 1 or snapshot.get('username') != username: raise ValueError('Cache belongs to a different profile.')
    if snapshot.get('status') not in ('ok', 'cached', 'unavailable'): raise ValueError('Invalid cache status.')
    if snapshot.get('days'):
        start, end = snapshot['period']['start'], snapshot['period']['end']
        validate_days(snapshot['days'], start, end)
        total = sum(d['count'] for d in snapshot['days']) if all(d['count'] is not None for d in snapshot['days']) else None
        if snapshot.get('total_contributions') != total: raise ValueError('Total differs from verified daily counts.')
        if not snapshot.get('source') or not snapshot.get('fetched_at'): raise ValueError('Missing source or timestamp.')
        if snapshot['status'] == 'unavailable': raise ValueError('Unavailable cache contains data.')
    elif snapshot.get('total_contributions') is not None or snapshot.get('status') != 'unavailable':
        raise ValueError('Empty data cannot imply zero or a verified status.')
    return snapshot


def read_cache(path, username):
    try: return validate_snapshot(json.loads(path.read_text(encoding='utf-8')), username)
    except (OSError, ValueError, KeyError, TypeError): return empty_snapshot(username)


def fetch_snapshot(username, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    end = now.date().isoformat()
    start = (now.date()-dt.timedelta(days=364)).isoformat()
    token = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
    days, source = None, None
    if token:
        try:
            document = json.loads(request('https://api.github.com/graphql', token, {'query': QUERY, 'variables': {'login': username, 'from': start+'T00:00:00Z', 'to': now.isoformat().replace('+00:00', 'Z')}}))
            days = parse_graphql(document, start, end)
            source = {'kind': 'github_graphql', 'url': 'https://github.com/'+username+'?tab=overview'}
        except (OSError, ValueError, KeyError, TypeError): pass
    if days is None:
        # GitHub's public endpoint can return the YEAR selected by `to`, ignoring
        # a cross-year `from`. Fetch each year explicitly and merge actual cells.
        merged, urls = {}, []
        for year in range(int(start[:4]), int(end[:4])+1):
            url = 'https://github.com/users/%s/contributions?from=%s-01-01&to=%s-12-31' % (username, year, year)
            parser = ContributionParser(); parser.feed(request(url))
            for day in parser.result(start, end): merged[day['date']] = day
            urls.append(url)
        days = [merged[key] for key in sorted(merged)]
        validate_days(days, start, end)
        source = {'kind': 'github_public_calendar', 'url': 'https://github.com/'+username+'?tab=overview', 'calendar_urls': urls}
    total = sum(day['count'] for day in days) if all(day['count'] is not None for day in days) else None
    return validate_snapshot(dict(schema_version=1, username=username, status='ok', source=source,
                                  period={'start': start, 'end': end}, fetched_at=now.replace(microsecond=0).isoformat().replace('+00:00', 'Z'),
                                  total_contributions=total, days=days), username)


def activity_svg(snapshot, dark=False, mobile=False):
    p = (dict(bg='#192d2b', text='#f1ecd8', muted='#b9cbb8', edge='#456455', earth='#724d37', grass='#9ac878', levels=['#30483c','#507744','#789b54','#a0c56e','#c8e898']) if dark else
         dict(bg='#f0f3e9', text='#203e32', muted='#476050', edge='#94ad98', earth='#b78659', grass='#6d934d', levels=['#d4dfca','#aec58e','#83a662','#5b8648','#315d3e']))
    w, h = (480, 400) if mobile else (960, 370)
    def r(x,y,bw,bh,color,extra=''): return '<rect x="%s" y="%s" width="%s" height="%s" fill="%s" %s/>'%(x,y,bw,bh,color,extra)
    def t(x,y,value,size=14,color=None,extra=''): return '<text x="%s" y="%s" font-size="%s" fill="%s" %s>%s</text>'%(x,y,size,color or p['muted'],extra,escape(str(value)))
    days=snapshot.get('days',[]); total=snapshot.get('total_contributions')
    title='The contribution garden'
    desc='Official GitHub calendar for %s. Each block is a verified day. Terrain reflects weekly activity levels, not commit counts.'%snapshot['username']
    b=r(0,0,w,h,p['bg'])+r(0,h-4,w,4,p['edge'])
    b+=t(24,34,title,21,p['text'],'font-weight="700"')
    b+=t(24,65,('%s contributions'%format(total,',') if total is not None else 'Official GitHub activity'),19,p['text'])
    if not days:
        b+=t(24,127,'Waiting for a verified GitHub calendar.',15,p['text'])+t(24,156,'No activity has been estimated.',13)
    else:
        start=dt.date.fromisoformat(days[0]['date']); end=dt.date.fromisoformat(days[-1]['date'])
        monday=start-dt.timedelta(days=start.weekday())
        if mobile: monday=max(monday,end-dt.timedelta(days=end.weekday(),weeks=25))
        shown=[d for d in days if dt.date.fromisoformat(d['date'])>=monday]
        b+=t(24,87,'Latest 26 weeks / 365-day total above' if mobile else '%s to %s / 365-day calendar'%(snapshot['period']['start'],snapshot['period']['end']),12)
        xo,yo,step=(40,123,16) if mobile else (56,123,16)
        sums={}; months=set()
        for day in shown:
            date=dt.date.fromisoformat(day['date']); week=(date-monday).days//7; x=xo+week*step; y=yo+date.weekday()*step
            sums[week]=sums.get(week,0)+day['level']
            if date.month not in months and (week==0 or date.day<=7):
                months.add(date.month); b+=t(x,112,date.strftime('%b'),10)
            label='%s: %s contributions'%(day['date'],day['count']) if day['count'] is not None else '%s: GitHub intensity %s/4; exact count unavailable'%(day['date'],day['level'])
            b+='<g><title>'+escape(label)+'</title>'+r(x,y,12,12,p['levels'][day['level']])+r(x,y+9,12,3,'#000','opacity=".14"')+r(x,y,12,2,'#fff','opacity=".16"')+'</g>'
        for i,label in [(0,'M'),(2,'W'),(4,'F')]: b+=t(24,yo+i*step+10,label,10)
        # A living slice of block terrain, tied to each week's real intensities.
        for week,value in sorted(sums.items()):
            x=xo+week*step; top=268-min(28,value)*.8
            b+=r(x,top,16,290-top,p['earth'])+r(x,top,16,4,p['grass'])
            b+=r(x+4,top+10,4,3,p['edge'],'opacity=".35"')
        b+=t(24,315,'Less',12)
        for i,color in enumerate(p['levels']): b+=r(62+i*15,305,11,11,color)
        b+=t(145,315,'More',12)
        b+=t(w-24,315,'Weekly terrain' if mobile else 'Terrain follows weekly activity intensity',11,extra='text-anchor="end"')
        source=snapshot.get('source') or {}; label='GitHub GraphQL' if source.get('kind')=='github_graphql' else 'GitHub public calendar'
        suffix=' / cached snapshot' if snapshot.get('status')=='cached' else ''
        b+=t(24,340,label+suffix,12)
        b+=t(24 if mobile else w-24,362 if mobile else 340,'Fetched '+snapshot['fetched_at'][:10]+' UTC',12,extra='' if mobile else 'text-anchor="end"')
        if mobile: b+=t(24,383,snapshot['period']['start']+' to '+snapshot['period']['end'],11)
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s" viewBox="0 0 %s %s" role="img" aria-labelledby="title desc"><title id="title">%s</title><desc id="desc">%s</desc><style>text{font-family:Consolas,Menlo,monospace}</style>%s</svg>\n'%(w,h,w,h,title,escape(desc),b)


def render_assets(snapshot):
    return {'activity-'+('mobile-' if mobile else '')+theme+'.svg': activity_svg(snapshot,theme=='dark',mobile) for mobile in (False,True) for theme in ('dark','light')}


def write_or_check(path, content, check):
    if check:
        if not path.exists() or path.read_text(encoding='utf-8') != content: raise ValueError('Outdated generated file: '+str(path))
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('w',encoding='utf-8',newline='\n') as handle: handle.write(content)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--offline',action='store_true'); parser.add_argument('--check',action='store_true'); parser.add_argument('--username')
    parser.add_argument('--output-dir',type=Path,default=ROOT/'assets'/'generated'); parser.add_argument('--data-file',type=Path,default=ROOT/'data'/'activity.json')
    args=parser.parse_args()
    if args.check and not args.offline: parser.error('--check requires --offline.')
    profile=json.loads((ROOT/'profile.json').read_text(encoding='utf-8')); username=args.username or profile['username']
    if not re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?',username): parser.error('Invalid GitHub username.')
    cached=read_cache(args.data_file,username)
    if args.check:
        # An invalid existing cache is a check failure, never silently replaced.
        validate_snapshot(json.loads(args.data_file.read_text(encoding='utf-8')),username)
    snapshot=cached
    if not args.offline:
        try: snapshot=fetch_snapshot(username)
        except (OSError,ValueError,KeyError,TypeError) as exc:
            snapshot=dict(cached); snapshot['status']='cached' if cached['days'] else 'unavailable'
            print('GitHub refresh failed (%s); preserving verified cache or explicit unknown state.'%type(exc).__name__,file=sys.stderr)
    if not args.check: write_or_check(args.data_file,json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n',False)
    for name,content in render_assets(snapshot).items(): write_or_check(args.output_dir/name,content,args.check)
    print('Verified activity assets.' if args.check else 'Updated activity assets: '+snapshot['status'])


if __name__=='__main__':
    try: main()
    except (ValueError,OSError,KeyError,TypeError) as exc:
        print(str(exc),file=sys.stderr); sys.exit(1)
