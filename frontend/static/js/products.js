// /static/js/products.js
import { get } from './api.js';

const el = document.getElementById('products');

function renderSkeleton(n=8){
  el.innerHTML = Array.from({length:n}).map(()=>`
    <div class="card">
      <div class="skeleton" style="height:200px"></div>
      <div class="card-body">
        <div class="skeleton" style="height:18px;width:70%"></div>
        <div class="skeleton" style="height:16px;width:40%"></div>
      </div>
    </div>
  `).join('');
}

function render(items){
  el.innerHTML = items.map(p=>`
    <article class="card" aria-labelledby="p-${p.id}">
      <img loading="lazy" src="${p.image || '/static/img/placeholder.png'}" alt="${p.name}">
      <div class="card-body">
        <h3 id="p-${p.id}" class="card-title">${p.name}</h3>
        <div class="card-price">${p.price ? p.price + '₫' : ''}</div>
        <div style="margin-top:auto">
          <a class="btn" href="/static/product_detail.html?id=${p.id}">Xem</a>
          <button class="btn secondary" data-id="${p.id}" onclick="addToCart(${p.id})">Thêm</button>
        </div>
      </div>
    </article>
  `).join('');
}

window.addToCart = function(id){
  // minimal local cart example
  const cart = JSON.parse(localStorage.getItem('cart')||'[]');
  cart.push({id, qty:1});
  localStorage.setItem('cart', JSON.stringify(cart));
  alert('Đã thêm vào giỏ');
};

async function init(){
  renderSkeleton();
  try{
    const data = await get('/products');
    render(data || []);
  }catch(e){
    el.innerHTML = `<p role="alert">Không thể tải danh sách sản phẩm</p>`;
    console.error(e);
  }
}

init();
