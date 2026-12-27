
document.addEventListener('click', function(e){
  var b = e.target.closest('.copy-btn');
  if(!b) return;
  var pre = b.closest('.code-wrap').querySelector('pre code');
  var txt = pre ? pre.innerText : '';
  if(navigator.clipboard && navigator.clipboard.writeText){
    navigator.clipboard.writeText(txt).then(function(){b.textContent='已复制';setTimeout(function(){b.textContent='复制'},1500)});
  } else {
    var ta=document.createElement('textarea');ta.value=txt;document.body.appendChild(ta);ta.select();document.execCommand('copy');document.body.removeChild(ta);b.textContent='已复制';setTimeout(function(){b.textContent='复制'},1500);
  }
});
var menuBtn=document.getElementById('menu-btn'), sidebar=document.querySelector('.sidebar');
if(menuBtn&&sidebar){menuBtn.addEventListener('click',function(){sidebar.classList.toggle('open')});document.addEventListener('click',function(e){if(!sidebar.contains(e.target)&&!menuBtn.contains(e.target))sidebar.classList.remove('open')});}
var input=document.getElementById('search-input'), box=document.getElementById('search-results'), docs=[];
if(input&&box){
  var prefix = location.pathname.split('/').slice(0,-1).join('/');
  prefix = prefix ? prefix + '/' : '';
  fetch(prefix + 'assets/search-index.json').then(function(r){return r.json()}).then(function(d){docs=d});
  function esc(s){return s.replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function search(){
    var q=input.value.trim().toLowerCase();
    if(!q){box.classList.remove('show');box.innerHTML='';return}
    var hits=docs.filter(function(d){return d.title.toLowerCase().indexOf(q)>=0||d.text.toLowerCase().indexOf(q)>=0}).slice(0,12);
    if(!hits.length){box.innerHTML='<div class="sr-snip" style="padding:10px">没有匹配结果</div>';box.classList.add('show');return}
    box.innerHTML=hits.map(function(d){
      var i=d.text.toLowerCase().indexOf(q);
      var snip=i>=0?d.text.slice(Math.max(0,i-30),i+80):d.text.slice(0,90);
      return '<a href="'+prefix+d.url+'"><div class="sr-title">'+esc(d.title)+'</div><div class="sr-snip">'+esc(snip)+'</div></a>';
    }).join('');
    box.classList.add('show');
  }
  input.addEventListener('input',search);
  document.addEventListener('click',function(e){if(!e.target.closest('.search-box'))box.classList.remove('show')});
  document.addEventListener('keydown',function(e){
    if(e.key==='/'&&document.activeElement!==input&&!/INPUT|TEXTAREA/.test(document.activeElement.tagName)){e.preventDefault();input.focus()}
    if(e.key==='Escape'){input.blur();box.classList.remove('show')}
  });
}
