// /static/js/product_detail.js
import { get } from './api.js';

const q = new URLSearchParams(location.search);
const id = q.get('id');
const el = document.getElementById('product');

function renderSkeleton(){
  el.innerHTML = `
    <div style="display:flex;flex-direction:column;gap:12px">
      <div class="skeleton" style="height:320px"></div>
      <div class="skeleton" style="height:24px;width:60%"></div>
      <div class="skeleton" style="height:18px;width:40%"></div>
      <div class="skeleton" style="height:80px"></div>
    </div>
  `;
}

function render(p){
  el.innerHTML = `
    <article class="card" style="display:flex;flex-direction:column">
      <img loading="lazy" src="${p.image || '/static/img/placeholder.png'}" alt="${p.name}">
      <div class="card-body">
        <h2 class="card-title">${p.name}</h2>
        <div class="card-price">${p.price ? p.price + '₫' : ''}</div>
        <p>${p.description || ''}</p>
        <div style="display:flex;gap:8px;margin-top:12px">
          <button class="btn" id="addBtn">Thêm vào giỏ</button>
        </div>
      </div>
    </article>
  `;
  document.getElementById('addBtn').addEventListener('click', ()=>{
    const cart = JSON.parse(localStorage.getItem('cart')||'[]');
    cart.push({id:p.id, qty:1});
    localStorage.setItem('cart', JSON.stringify(cart));
    alert('Đã thêm vào giỏ');
  });
}

async function init(){
  if(!id){ el.innerHTML = '<p role="alert">Sản phẩm không hợp lệ</p>'; return; }
  renderSkeleton();
  try{
    const p = await get(`/products/${id}`);
    render(p);
  }catch(e){
    el.innerHTML = `<p role="alert">Không thể tải sản phẩm</p>`;
    console.error(e);
  }
}

init();
