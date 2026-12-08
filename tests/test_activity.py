"""Regression checks for honest contribution data and cache behavior."""
import datetime as dt
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

SPEC=importlib.util.spec_from_file_location('activity',Path(__file__).resolve().parents[1]/'scripts'/'update_activity.py')
activity=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(activity)


class ActivityTests(unittest.TestCase):
    def test_tooltips_preserve_exact_zero_and_large_count(self):
        parser=activity.ContributionParser()
        parser.feed('''<td id="a" data-date="2026-12-01" data-level="4"></td><td id="b" data-date="2026-12-02" data-level="0"></td>
        <tool-tip for="a">1,203 contributions on December 1st.</tool-tip><tool-tip for="b">No contributions on December 2nd.</tool-tip>''')
        self.assertEqual([d['count'] for d in parser.result('2026-12-01','2026-12-02')],[1203,0])

    def test_intensity_is_never_guessed_as_contribution_count(self):
        parser=activity.ContributionParser(); parser.feed('<td data-date="2026-12-01" data-level="3"></td>')
        day=parser.result('2026-12-01','2026-12-01')[0]
        self.assertIsNone(day['count']); self.assertEqual(day['level'],3)

    def test_legacy_markup_and_date_filter(self):
        parser=activity.ContributionParser()
        parser.feed('<rect data-date="2026-11-30" data-level="1" data-count="2"/><rect data-date="2026-12-01" data-level="2" data-count="7"/>')
        self.assertEqual(parser.result('2026-12-01','2026-12-01'),[dict(date='2026-12-01',level=2,count=7)])

    def test_error_html_never_becomes_zero_calendar(self):
        parser=activity.ContributionParser(); parser.feed('<p>GitHub temporarily unavailable</p>')
        with self.assertRaises(ValueError): parser.result('2026-01-01','2026-12-31')

    def test_incomplete_calendar_and_duplicates_rejected(self):
        days=[dict(date='2026-12-01',level=0,count=0)]
        with self.assertRaises(ValueError): activity.validate_days(days,'2026-12-01','2026-12-02')
        with self.assertRaises(ValueError): activity.validate_days(days*2,'2026-12-01','2026-12-02')

    def test_invalid_negative_and_boolean_counts_rejected(self):
        for value in (-1,True):
            with self.subTest(value=value),self.assertRaises(ValueError):
                activity.validate_days([dict(date='2026-12-01',level=1,count=value)],'2026-12-01','2026-12-01')

    def test_cache_user_must_match(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'activity.json'
            path.write_text(json.dumps(activity.empty_snapshot('SomeoneElse')),encoding='utf-8')
            result=activity.read_cache(path,'Ylong4004')
        self.assertEqual(result,activity.empty_snapshot('Ylong4004'))

    def test_graphql_errors_and_missing_user_rejected(self):
        for value in ({'errors':[{'message':'rate limit'}]},{'data':{'user':None}}):
            with self.assertRaises(ValueError): activity.parse_graphql(value,'2026-12-01','2026-12-01')

    def test_graphql_calendar_exact_counts(self):
        data={'data':{'user':{'contributionsCollection':{'contributionCalendar':{'totalContributions':7,'weeks':[{'contributionDays':[{'date':'2026-12-01','contributionCount':7,'contributionLevel':'SECOND_QUARTILE'}]}]}}}}}
        self.assertEqual(activity.parse_graphql(data,'2026-12-01','2026-12-01'),[dict(date='2026-12-01',count=7,level=2)])

    def test_cross_year_public_endpoint_is_merged_not_zero_filled(self):
        calls=[]
        def fake_request(url,token=None,payload=None):
            calls.append(url)
            # Match the observed GitHub behavior: `to` selects a whole year.
            year=int(url.split('to=')[1][:4])
            return ''.join('<rect data-date="%s" data-level="1" data-count="2"/>'%date for date in activity.calendar_dates('%s-01-01'%year,'%s-12-31'%year))
        with patch.dict(activity.os.environ,{},clear=True),patch.object(activity,'request',fake_request):
            snapshot=activity.fetch_snapshot('Ylong4004',dt.datetime(2026,12,8,2,0,tzinfo=dt.timezone.utc))
        self.assertEqual(len(calls),2); self.assertEqual(len(snapshot['days']),365)
        self.assertEqual(snapshot['total_contributions'],730)
        self.assertEqual(snapshot['days'][0]['date'],'2025-12-09')

    def test_unknown_snapshot_and_svg_variants(self):
        snapshot=activity.empty_snapshot('Ylong4004')
        for name,content in activity.render_assets(snapshot).items():
            with self.subTest(name=name):
                self.assertEqual(ET.fromstring(content).get('role'),'img')
                self.assertIn('Waiting for a verified',content)
                self.assertNotIn('0 contributions',content)

    def test_unknown_daily_counts_keep_total_unknown(self):
        snapshot=activity.empty_snapshot('Ylong4004')
        snapshot.update(status='ok',period={'start':'2026-12-01','end':'2026-12-01'},source={'kind':'github_public_calendar'},fetched_at='2026-12-02T00:00:00Z',days=[dict(date='2026-12-01',count=None,level=3)])
        activity.validate_snapshot(snapshot,'Ylong4004')
        self.assertIn('exact count unavailable',activity.activity_svg(snapshot))
        snapshot['total_contributions']=3
        with self.assertRaises(ValueError): activity.validate_snapshot(snapshot,'Ylong4004')


if __name__=='__main__': unittest.main()
