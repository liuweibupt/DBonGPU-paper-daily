import json
from datetime import date, timedelta

import pytest

from src.display.html_display import ARCHIVE_DATES_FILE, HTMLDisplay


@pytest.mark.parametrize('feed, subdirectory', [('db', ''), ('architecture', 'architecture')])
def test_archive_links_to_latest_issue_after_an_update(tmp_path, feed, subdirectory):
    display = HTMLDisplay(feed=feed)
    index = tmp_path / subdirectory / 'index.html'
    older_date, newer_date = '2026-11-23', '2026-11-26'
    display.save_daily([], str(index), older_date)
    archive = index.with_name(f'{older_date}.html')
    original_archive = archive.read_text(encoding='utf-8')

    display.save_daily([], str(index), newer_date)

    assert archive.read_text(encoding='utf-8') == original_archive
    assert '<a class="daily-archive-latest" href="index.html">最新日报</a>' in original_archive
    assert f'<a href="{older_date}.html" aria-current="page">' in original_archive
    assert f'<a href="{newer_date}.html" aria-current="page">' in index.read_text(encoding='utf-8')
    assert '本期暂无新的推荐论文。' in original_archive
    assert json.loads(index.with_name(ARCHIVE_DATES_FILE).read_text(encoding='utf-8')) == [newer_date, older_date]
    assert (index.parent / 'assets' / 'daily-archive.js').is_file()


def test_archive_has_ten_initial_dates_with_older_fallback_links():
    day = date(2026, 11, 29)
    dates = [(day - timedelta(days=offset)).isoformat() for offset in range(11)]
    html = HTMLDisplay().generate_daily_html([], dates[0], dates)
    initial, older = html.split('<details class="daily-archive-fallback">')

    assert '共 11 期' in initial
    assert initial.split('<ul class="daily-archive-dates">')[1].count('<li>') == 10
    assert f'href="{dates[-1]}.html"' in older
