// /static/js/auth.js
import { post } from './api.js';

document.getElementById('loginForm')?.addEventListener('submit', async (e)=>{
  e.preventDefault();
  const fd = new FormData(e.target);
  const body = { email: fd.get('email'), password: fd.get('password') };
  try{
    await post('/auth/login', body);
    location.href = '/static/index.html';
  }catch(err){
    alert('Đăng nhập thất bại');
    console.error(err);
  }
});

document.getElementById('registerForm')?.addEventListener('submit', async (e)=>{
  e.preventDefault();
  const fd = new FormData(e.target);
  const body = { name: fd.get('name'), email: fd.get('email'), password: fd.get('password') };
  try{
    await post('/auth/register', body);
    alert('Đăng ký thành công');
    location.href = '/static/login.html';
  }catch(err){
    alert('Đăng ký thất bại');
    console.error(err);
  }
});
