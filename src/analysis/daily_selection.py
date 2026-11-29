"""Keep daily recommendations unique across issues of the same feed."""

import json
import re
from datetime import date
from pathlib import Path


def _submission_id(paper):
    return re.sub(r'v\d+$', '', paper['id'])


def omit_previously_recommended(papers, report_directory, issue_date):
    """Filter the candidate pool before ranking, using only earlier issues of the feed."""
    if not papers:
        return []

    seen = set()
    for path in Path(report_directory).glob('????-??-??.json'):
        if path.stem >= issue_date or not path.is_file():
            continue
        try:
            if date.fromisoformat(path.stem).isoformat() != path.stem:
                continue
        except ValueError:
            continue
        try:
            previous = json.loads(path.read_text(encoding='utf-8'))
        except (OSError, ValueError) as error:
            raise RuntimeError(f'Cannot read earlier daily issue {path}') from error
        seen.update(_submission_id(paper) for paper in previous if paper.get('id'))

    recommendations = []
    for paper in papers:
        submission_id = _submission_id(paper)
        if submission_id not in seen:
            recommendations.append(paper)
            seen.add(submission_id)
    return recommendations
