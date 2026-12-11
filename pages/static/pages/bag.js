const bagTrigger = document.querySelector('[data-bag-trigger]');
const bagDrawer = document.getElementById('bag-drawer');
const bagContent = bagDrawer.querySelector('[data-bag-content]');
let updatingBag = false;

function updateBagDrawer(html) {
    bagContent.innerHTML = html;
    const count = bagContent.querySelector('[data-bag-count]').dataset.bagCount;
    const badge = bagTrigger.querySelector('.bag-count');
    badge.textContent = count;
    badge.hidden = count === '0';
    bagTrigger.setAttribute('aria-label', `Shopping bag, ${count} items`);
}

bagTrigger.addEventListener('click', async (event) => {
    if (!bagDrawer.showModal || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (updatingBag) return;
    updatingBag = true;
    bagContent.textContent = 'Loading your bag…';
    bagDrawer.showModal();
    try {
        const response = await fetch(bagTrigger.dataset.drawerUrl);
        if (!response.ok) throw new Error('Bag unavailable');
        updateBagDrawer(await response.text());
    } catch {
        window.location.assign(bagTrigger.href);
    } finally {
        updatingBag = false;
    }
});

bagDrawer.addEventListener('click', (event) => {
    if (event.target === bagDrawer) bagDrawer.close();
});

bagDrawer.addEventListener('submit', async (event) => {
    const form = event.target;
    if (!form.matches('[data-bag-change]')) return;
    event.preventDefault();
    if (updatingBag) return;
    updatingBag = true;
    const submitter = event.submitter;
    const data = new FormData(form);
    data.set(submitter.name, submitter.value);
    submitter.disabled = true;
    try {
        const response = await fetch(form.action, {method: 'POST', body: data});
        if (!response.ok) throw new Error('Bag unavailable');
        updateBagDrawer(await response.text());
        bagDrawer.querySelector('.bag-drawer-heading button').focus();
    } catch {
        window.location.assign(bagTrigger.href);
    } finally {
        updatingBag = false;
    }
});
