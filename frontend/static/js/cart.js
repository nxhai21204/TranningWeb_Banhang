// /static/js/cart.js
import { get, post } from './api.js';

const el = document.getElementById('cartList');

function renderEmpty(){
  el.innerHTML = '<p>Giỏ hàng trống</p>';
}

function renderItems(items){
  el.innerHTML = items.map(it=>`
    <div style="display:flex;gap:12px;align-items:center;padding:12px;border:1px solid #eee;border-radius:8px;margin-bottom:8px">
      <div style="flex:1">
        <div><strong>${it.name}</strong></div>
        <div class="muted">${it.price ? it.price + '₫' : ''}</div>
      </div>
      <div>
        <span>Qty: ${it.qty}</span>
      </div>
    </div>
  `).join('');
}

async function loadCart(){
  const local = JSON.parse(localStorage.getItem('cart')||'[]');
  if(local.length===0){ renderEmpty(); return; }
  // fetch product details in parallel
  try{
    const promises = local.map(i => get(`/products/${i.id}`));
    const products = await Promise.all(promises);
    const items = products.map((p, idx)=>({ ...p, qty: local[idx].qty }));
    renderItems(items);
  }catch(e){
    el.innerHTML = '<p role="alert">Không thể tải giỏ hàng</p>';
    console.error(e);
  }
}

document.getElementById('checkout').addEventListener('click', async ()=>{
  const local = JSON.parse(localStorage.getItem('cart')||'[]');
  if(local.length===0){ alert('Giỏ hàng trống'); return; }
  try{
    // minimal example: send order to backend
    await post('/orders', { items: local });
    localStorage.removeItem('cart');
    alert('Đặt hàng thành công');
    loadCart();
  }catch(e){
    alert('Lỗi khi đặt hàng');
    console.error(e);
  }
});

loadCart();
