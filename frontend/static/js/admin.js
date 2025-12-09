// /static/js/admin.js
import { get, post, put, del } from './api.js';

const adminArea = document.getElementById('adminArea');

async function loadCategories(){
  try{
    const cats = await get('/categories');
    adminArea.innerHTML = `
      <h2>Categories</h2>
      <ul>${cats.map(c=>`<li>${c.name} <button onclick="deleteCat(${c.id})">Xóa</button></li>`).join('')}</ul>
      <form id="catForm"><input name="name" placeholder="Tên category"><button>Thêm</button></form>
    `;
    document.getElementById('catForm').addEventListener('submit', async (e)=>{
      e.preventDefault();
      const name = new FormData(e.target).get('name');
      await post('/categories', { name });
      loadCategories();
    });
  }catch(e){
    adminArea.innerHTML = '<p>Không thể tải admin</p>';
    console.error(e);
  }
}

window.deleteCat = async function(id){
  if(!confirm('Xác nhận xóa?')) return;
  try{ await del(`/categories/${id}`); loadCategories(); }catch(e){ alert('Lỗi'); }
};

loadCategories();
