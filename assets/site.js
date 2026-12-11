(() => {
  const menu=document.querySelector('.menu-toggle');
  const nav=document.querySelector('.site-nav');
  if(menu&&nav){
    const mobile=window.matchMedia('(max-width: 760px)');
    function sync(){menu.hidden=!mobile.matches;nav.classList.toggle('is-collapsed',mobile.matches);menu.setAttribute('aria-expanded',String(!mobile.matches));}
    sync();mobile.addEventListener('change',sync);
    menu.addEventListener('click',()=>{const expanded=menu.getAttribute('aria-expanded')==='true';menu.setAttribute('aria-expanded',String(!expanded));nav.classList.toggle('is-collapsed',expanded);});
    nav.addEventListener('click',e=>{if(mobile.matches&&e.target.closest('a')){menu.setAttribute('aria-expanded','false');nav.classList.add('is-collapsed');}});
  }
  const filters=document.querySelector('.filters');
  if(filters){
    filters.hidden=false;
    const search=document.querySelector('#pub-search'),year=document.querySelector('#pub-year'),role=document.querySelector('#pub-role');
    const groups=[...document.querySelectorAll('.pub-group')];
    const records=[...document.querySelectorAll('.pub-group .pub-entry')];
    const count=document.querySelector('.result-count'),empty=document.querySelector('.empty-message');
    function update(){
      const terms=search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);let total=0;
      records.forEach(r=>{const ok=terms.every(t=>r.dataset.search.toLowerCase().includes(t))&&(!year.value||year.value===r.dataset.year)&&(!role.value||role.value===r.dataset.category);r.hidden=!ok;if(ok)total++;});
      groups.forEach(g=>{g.hidden=!g.querySelector('.pub-entry:not([hidden])');});
      empty.hidden=total>0;count.hidden=false;count.textContent=`Showing ${total} of ${records.length} records`;
    }
    [search,year,role].forEach(e=>e.addEventListener(e===search?'input':'change',update));
    document.querySelectorAll('.jump-links a[href^="#"]').forEach(link=>link.addEventListener('click',()=>{search.value='';year.value='';role.value='';update();}));
    update();
  }
  const print=document.querySelector('.print-button');if(print){print.hidden=false;print.addEventListener('click',()=>window.print());}
})();
