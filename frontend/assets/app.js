let state = { products: [], selectedId: null };

async function fetchProducts() {
  const res = await fetch('/api/products');
  return await res.json();
}

async function refreshProducts() {
  await fetch('/api/refresh', { method: 'POST' });
  state.products = await fetchProducts();
  state.selectedId = state.products[0]?.id || null;
  render();
}

function selectProduct(id) {
  state.selectedId = id;
  render();
}

function selectedProduct() {
  return state.products.find(p => p.id === state.selectedId) || state.products[0];
}

function render() {
  const selected = selectedProduct();
  document.getElementById('root').innerHTML = `
    <header class="header">
      <h1>Dell Products Explorer</h1>
      <div class="muted">Daily 5-product collection dashboard</div>
    </header>
    <main class="shell">
      <section class="panel">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;">
          <h2>Products</h2>
          <button onclick="refreshProducts()">Refresh Products</button>
        </div>
        <div class="cards">
          ${state.products.map(p => `
            <div class="card ${p.id === state.selectedId ? 'active' : ''}" onclick="selectProduct(${p.id})">
              <strong>${p.title}</strong>
              <div class="muted">${p.summary}</div>
            </div>
          `).join('')}
        </div>
      </section>
      <section class="panel">
        ${selected ? `
          <h2>${selected.title}</h2>
          ${selected.image_url ? `<img class="image" src="${selected.image_url}" alt="${selected.title}" />` : '<div class="muted">No image collected yet.</div>'}
          <p><strong>Summary:</strong> ${selected.summary}</p>
          <p><strong>Details:</strong> ${selected.details}</p>
          <p><strong>Source:</strong> <a href="${selected.source_url}" target="_blank">${selected.source_url}</a></p>
          <p class="muted">Collected at: ${selected.collected_at}</p>
        ` : '<div class="muted">No products loaded yet. Click refresh.</div>'}
      </section>
    </main>
  `;
}

async function init() {
  state.products = await fetchProducts();
  if (!state.products.length) {
    await refreshProducts();
    return;
  }
  state.selectedId = state.products[0]?.id || null;
  render();
}

init();
