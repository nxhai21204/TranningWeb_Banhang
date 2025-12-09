// /static/js/index.js
import { get } from './api.js';

const featuredEl = document.getElementById('featured');

function renderSkeleton(count=4){
  featuredEl.innerHTML = Array.from({length:count}).map(()=>`
    <div class="card">
      <div class="skeleton" style="height:200px"></div>
      <div class="card-body">
        <div class="skeleton" style="height:18px;width:60%"></div>
        <div class="skeleton" style="height:16px;width:40%"></div>
      </div>
    </div>
  `).join('');
}

function renderProducts(items){
  featuredEl.innerHTML = items.map(p=>`
    <article class="card" aria-labelledby="p-${p.id}">
      <img loading="lazy" src="${p.image || '/static/img/placeholder.png'}" alt="${p.name}">
      <div class="card-body">
        <h3 id="p-${p.id}" class="card-title">${p.name}</h3>
        <div class="card-price">${p.price ? p.price + '₫' : ''}</div>
        <a class="btn" href="/static/product_detail.html?id=${p.id}">Xem</a>
      </div>
    </article>
  `).join('');
}

async function init(){
  renderSkeleton();
  try{
    const data = await get('/products');
    renderProducts(data || []);
  }catch(err){
    featuredEl.innerHTML = `<p role="alert">Không thể tải sản phẩm</p>`;
    console.error(err);
  }
}

init();
