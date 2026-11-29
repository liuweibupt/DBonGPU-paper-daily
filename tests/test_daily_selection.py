import json
from unittest.mock import Mock

import pytest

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


def test_daily_pipeline_ranks_unseen_candidates_before_limiting_results(tmp_path, monkeypatch):
    pytest.importorskip('feedparser')
    import main

    def paper(number, submitted, title='GPU database query processing', category='cs.AR'):
        return {
            'id': f'2611.{number:05}',
            'title': title,
            'abstract': '',
            'categories': [category],
            'published_date': submitted,
        }

    repeated = [paper(number, '2026-11-28T12:00:00Z') for number in range(1, 11)]
    db_unseen = paper(11, '2026-11-27T12:00:00Z')
    arch_unseen = paper(12, '2026-11-26T12:00:00Z')
    unseen = paper(13, '2026-11-27T13:00:00Z')
    unrelated = {
        **paper(14, '2026-11-27T14:00:00Z', 'Edge inference on low-power cameras', category='cs.DC'),
        'abstract': 'We evaluate GPU-accelerated offloading for image recognition.',
    }
    architecture_dir = tmp_path / 'architecture'
    architecture_dir.mkdir()
    (tmp_path / '2026-11-28.json').write_text(json.dumps([*repeated, arch_unseen]), encoding='utf-8')
    (architecture_dir / '2026-11-28.json').write_text(json.dumps([*repeated, db_unseen]), encoding='utf-8')

    fetch = Mock(return_value=[*repeated, db_unseen, arch_unseen, unrelated, unseen])
    rank = Mock(side_effect=lambda papers, top_k=10: papers[:top_k])
    monkeypatch.setattr(main.ArxivFetcher, 'fetch_daily_papers', fetch)
    monkeypatch.setattr(main, 'Recommender', lambda: Mock(recommend=rank))
    monkeypatch.setattr(main, 'enrich_gpu_db_papers', Mock())
    monkeypatch.setattr(main, 'enrich_architecture_papers', Mock())

    main.run_daily_pipeline(None, Mock(), '2026-11-29', True, str(tmp_path / 'index.html'), 'all')

    fetch.assert_called_once_with('2026-11-29')
    assert rank.call_args.args[0] == [db_unseen, unseen]
    assert json.loads((tmp_path / '2026-11-29.json').read_text(encoding='utf-8')) == [db_unseen, unseen]
    assert json.loads((architecture_dir / '2026-11-29.json').read_text(encoding='utf-8')) == [unseen, arch_unseen]
