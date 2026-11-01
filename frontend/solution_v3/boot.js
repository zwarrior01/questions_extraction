// picks a sample from the list (or #ID in the address) and mounts it
(function () {
    const list = window.QX_STUDIO_EXAMPLES || [], pick = document.getElementById('pick'), app = document.getElementById('app');
    let view = null;
    pick.innerHTML = list.map(s => `<option value="${s.id}">${s.subject.split(' · ')[0]}: ${s.title}</option>`).join('');
    function show() {
        const id = location.hash.slice(1), spec = list.find(s => s.id === id) || list[0];
        if (!spec) return;
        pick.value = spec.id;
        if (view) view.destroy();
        view = QXStudio.mount(app, spec, { katex: window.katex, figures: window.QXFigures });
        scrollTo(0, 0);
    }
    pick.addEventListener('change', () => { location.hash = pick.value; });
    addEventListener('hashchange', show);
    show();
})();
