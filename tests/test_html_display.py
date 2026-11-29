import pytest

from src.display.html_display import HTMLDisplay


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
    assert '<a class="archive-latest" href="index.html">最新日报</a>' in original_archive
    assert f'<a href="{older_date}.html" aria-current="page">' in original_archive
    assert f'<a href="{newer_date}.html" aria-current="page">' in index.read_text(encoding='utf-8')
