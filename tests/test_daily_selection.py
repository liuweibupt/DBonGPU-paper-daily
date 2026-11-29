import json

from src.analysis.daily_selection import omit_previously_recommended


def test_daily_selection_omits_earlier_issues_and_version_duplicates(tmp_path):
    def archive(filename, *ids):
        path = tmp_path / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps([{'id': paper_id} for paper_id in ids]), encoding='utf-8')

    archive('2026-11-12.json', '2611.00001v1')
    archive('2026-11-31.json', '2611.00002')
    archive('2026-12-01.json', '2611.00003')
    archive('2026-12-02.json', '2611.00004')
    archive('top100.json', '2611.00005')
    archive('architecture/2026-11-30.json', '2611.00006')
    candidates = [
        {'id': paper_id}
        for paper_id in ('2611.00001v2', '2611.00006', '2611.00002', '2611.00003', '2611.00004',
                         '2611.00005v2', '2611.00005v1')
    ]

    result = omit_previously_recommended(candidates, tmp_path, '2026-12-01')

    assert result == candidates[1:-1]
    assert omit_previously_recommended(candidates[:1], tmp_path, '2026-12-01') == []
