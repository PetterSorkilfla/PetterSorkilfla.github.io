// Switches between the serious and the unserious look, and remembers the choice in the browser.
// Runs in <head>, so the right look is there before the page shows.
(function () {
    const style = document.getElementById('unserious-style');
    let unserious = false;

    function load() {
        try {
            unserious = localStorage.getItem('mode') === 'unserious';
        } catch { /* Storage can be blocked. Then the choice only lasts on this page */ }
    }

    function show() {
        style.media = unserious ? 'all' : 'not all';
        const button = document.querySelector('.mode-button');
        if (!button) return;
        button.textContent = unserious ? 'Serious mode' : 'Unserious mode';
        // The way in is only on the front page, the way out is on every page
        button.hidden = !unserious && !('front' in button.dataset);
    }

    load();
    show();

    document.addEventListener('DOMContentLoaded', function () {
        show();
        document.querySelector('.mode-button').addEventListener('click', function () {
            unserious = !unserious;
            try {
                localStorage.setItem('mode', unserious ? 'unserious' : 'serious');
            } catch { /* See load() */ }
            show();
            window.scrollTo(0, 0);
        });
    });

    // Going back can show a saved copy of the page from before the switch
    window.addEventListener('pageshow', function (event) {
        if (!event.persisted) return;
        load();
        show();
    });
})();
