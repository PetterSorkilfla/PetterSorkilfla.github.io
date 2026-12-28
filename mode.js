// The unserious look has its own address: the same page with ?unserious at the end.
// Without it the page is always serious, and nothing is saved in the browser.
// Runs in <head>, so the right look is there before the page shows.
(function () {
    const unserious = new URLSearchParams(location.search).has('unserious');

    function address(link, wanted) {
        const url = new URL(link, location.href);
        url.searchParams.delete('unserious');
        if (wanted) url.search += (url.search ? '&' : '?') + 'unserious';
        return url.href;
    }

    if (unserious) {
        document.getElementById('unserious-style').media = 'all';

        // Stay in unserious mode when moving around the site, also in a new tab
        ['click', 'auxclick', 'contextmenu'].forEach(function (type) {
            document.addEventListener(type, function (event) {
                const link = event.target.closest('a[href]');
                if (!link || link.origin !== location.origin || link.matches('.mode-button')) return;
                link.href = address(link.href, true);
            }, true);
        });
    }

    document.addEventListener('DOMContentLoaded', function () {
        const button = document.querySelector('.mode-button');
        button.href = address(location.href, !unserious);
        button.textContent = unserious ? 'Serious mode' : 'Unserious mode';
        // The way in is only on the front page, the way out is on every page
        button.hidden = !unserious && !('front' in button.dataset);
    });
})();
