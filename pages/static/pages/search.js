const searchForm = document.querySelector('.search-top');
const searchField = document.getElementById('product-search');
const results = document.querySelector('.search-products');
let timer;
let pending;

searchField.addEventListener('input', () => {
    clearTimeout(timer);
    pending?.abort();
    timer = setTimeout(async () => {
        const controller = new AbortController();
        pending = controller;
        const url = new URL(searchForm.action);
        url.searchParams.set('q', searchField.value);
        url.searchParams.set('partial', '1');
        try {
            const response = await fetch(url, {signal: controller.signal});
            if (!response.ok) throw new Error('Search failed');
            const html = await response.text();
            if (!controller.signal.aborted) results.innerHTML = html;
        } catch (error) {
            if (error.name !== 'AbortError') {
                results.textContent = 'Live search is unavailable. Press Enter to search.';
            }
        }
    }, 200);
});
