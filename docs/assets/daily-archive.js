(() => {
    const archive = document.querySelector('.daily-archive');
    if (!archive) return;

    const toggle = archive.querySelector('.daily-archive-toggle');
    const content = archive.querySelector('.daily-archive-content');
    const narrowScreen = window.matchMedia('(max-width: 940px)');

    function setExpanded(expanded) {
        if (!expanded && content.contains(document.activeElement)) toggle.focus();
        toggle.setAttribute('aria-expanded', String(expanded));
        toggle.textContent = expanded ? '收起日期' : '查看日期';
        content.hidden = !expanded;
    }

    function syncDisclosure() {
        toggle.hidden = !narrowScreen.matches;
        setExpanded(!narrowScreen.matches);
    }

    toggle.addEventListener('click', () => setExpanded(content.hidden));
    narrowScreen.addEventListener('change', syncDisclosure);
    syncDisclosure();

    async function loadDates() {
        let dates;
        try {
            const response = await fetch(archive.dataset.datesUrl, { cache: 'no-cache' });
            if (!response.ok) return;
            dates = await response.json();
        } catch {
            return;
        }
        if (!Array.isArray(dates) || dates.length === 0 || !dates.every(isIssueDate)) return;

        const { currentDate } = archive.dataset;
        const pageSize = Number(archive.dataset.pageSize) || 10;
        const ordered = [...new Set(dates)].sort().reverse();
        const pages = Math.ceil(ordered.length / pageSize);
        const count = archive.querySelector('.daily-archive-count');
        const list = archive.querySelector('.daily-archive-dates');
        const fallback = archive.querySelector('.daily-archive-fallback');
        const pagination = archive.querySelector('.daily-archive-pagination');
        const previous = pagination.querySelector('[data-prev]');
        const next = pagination.querySelector('[data-next]');
        const page = pagination.querySelector('[data-page]');
        const requestedPage = Number(new URLSearchParams(window.location.search).get('archive'));
        let index = Number.isSafeInteger(requestedPage)
            ? Math.max(0, Math.min(requestedPage - 1, pages - 1))
            : 0;

        function renderPage() {
            const start = index * pageSize;
            const archivePage = index === 0 ? '' : `?archive=${index + 1}`;
            const items = ordered.slice(start, start + pageSize).map(date => {
                const item = document.createElement('li');
                const link = document.createElement('a');
                link.href = `${date}.html${archivePage}`;
                link.textContent = date;
                if (date === currentDate) link.setAttribute('aria-current', 'page');
                item.append(link);
                return item;
            });

            list.replaceChildren(...items);
            page.textContent = `第 ${index + 1} / ${pages} 页`;
            previous.setAttribute('aria-disabled', String(index === 0));
            next.setAttribute('aria-disabled', String(index === pages - 1));
        }

        previous.addEventListener('click', () => {
            if (index === 0) return;
            index -= 1;
            renderPage();
        });
        next.addEventListener('click', () => {
            if (index === pages - 1) return;
            index += 1;
            renderPage();
        });

        count.textContent = `共 ${ordered.length} 期 · 每页 ${pageSize} 期`;
        renderPage();
        if (fallback) fallback.hidden = true;
        pagination.hidden = false;
    }

    function isIssueDate(value) {
        return typeof value === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(value);
    }

    loadDates();
})();
