(function(){
  // When the pages are opened straight from a folder, point links at the actual files.
  if(location.protocol==='file:')document.querySelectorAll('a[href$="/"]').forEach(function(a){
    if(!/^[a-z]+:/i.test(a.getAttribute('href')))a.setAttribute('href',a.getAttribute('href')+'index.html');});

  var top=document.querySelector('.to-top');
  if(top){var f=function(){top.classList.toggle('show',scrollY>100)};addEventListener('scroll',f,{passive:true});f();
    top.addEventListener('click',function(e){e.preventDefault();scrollTo({top:0})});}

  var items=[].slice.call(document.querySelectorAll('.entry>li'));
  items.forEach(function(li){li.querySelector('button').addEventListener('click',function(){
    var on=!li.classList.contains('show');items.forEach(function(x){x.classList.remove('show')});li.classList.toggle('show',on);});});

  var grid=document.querySelector('.grid');
  if(!grid||!window.HTMLDialogElement)return;
  var links=[].slice.call(grid.querySelectorAll('a')),photos=grid.dataset.kind==='photos',dark=grid.dataset.kind!=='objects';
  var d=document.createElement('dialog');d.className=dark?'dark':'';
  d.innerHTML='<div class="viewer"><button class="v-close" aria-label="关闭 Close"></button><div class="caption"></div><div style="position:relative"><div class="stage"><img alt=""><video controls loop muted playsinline hidden></video></div><div class="dots"></div></div></div><button class="v-prev" aria-label="上一张 Previous"></button><button class="v-next" aria-label="下一张 Next"></button>';
  document.body.appendChild(d);
  var q=function(s){return d.querySelector(s)},img=q('.stage img'),vid=q('.stage video'),dots=q('.dots'),set=[],at=0,from=null;
  function show(n){at=(n+set.length)%set.length;if(photos)from=links[at];
    var film=/\.(mp4|webm)$/i.test(set[at]);d.classList.toggle('film',film);img.hidden=film;vid.hidden=!film;vid.pause();
    if(film){img.removeAttribute('src');vid.src=set[at];vid.setAttribute('aria-label',img.alt||from.querySelector('img').alt);var pl=vid.play();if(pl)pl.catch(function(){});}
    else{vid.removeAttribute('src');vid.load();img.src=set[at];}
    if(photos)img.alt=from.querySelector('img').alt;
    [].forEach.call(dots.children,function(b,i){i===at?b.setAttribute('aria-current','true'):b.removeAttribute('aria-current')});
    var nx=set[(at+1)%set.length];if(set.length>1&&!/\.(mp4|webm)$/i.test(nx))new Image().src=nx;}
  // animated pictures play in the grid while the mouse is over them
  if(matchMedia('(hover:hover)').matches)links.forEach(function(a){if(a.dataset.type!=='gif')return;var t=a.querySelector('img'),still=t.getAttribute('src');
    a.addEventListener('mouseenter',function(){t.src=a.getAttribute('href')});a.addEventListener('mouseleave',function(){t.src=still});});
  links.forEach(function(a,i){a.addEventListener('click',function(e){
    if(e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();from=a;
    set=photos?links.map(function(l){return l.getAttribute('href')}):a.dataset.images.split('|');
    var c=a.parentNode.querySelector('.text');q('.caption').innerHTML=c?c.innerHTML:'';
    img.alt=a.querySelector('img').alt;d.setAttribute('aria-label',img.alt);
    var many=set.length>1;q('.v-prev').hidden=q('.v-next').hidden=!many;dots.innerHTML='';dots.hidden=!many||photos;
    if(many&&!photos)set.forEach(function(_,k){var b=document.createElement('button');b.setAttribute('aria-label',(k+1)+' / '+set.length);b.onclick=function(){show(k)};dots.appendChild(b)});
    show(photos?i:0);d.showModal();d.scrollTop=0;document.documentElement.style.overflow='hidden';});});
  q('.v-close').onclick=function(){d.close()};
  q('.v-prev').onclick=function(){show(at-1)};q('.v-next').onclick=function(){show(at+1)};
  d.addEventListener('close',function(){document.documentElement.style.overflow='';img.removeAttribute('src');vid.pause();vid.removeAttribute('src');vid.load();if(from)from.focus()});
  d.addEventListener('click',function(e){if(e.target===d||e.target.className==='stage'&&dark)d.close()});
  d.addEventListener('keydown',function(e){if(set.length<2)return;if(e.key==='ArrowLeft')show(at-1);if(e.key==='ArrowRight')show(at+1)});
  var x0=null;d.addEventListener('touchstart',function(e){x0=e.touches.length===1?e.touches[0].clientX:null},{passive:true});
  d.addEventListener('touchend',function(e){if(x0===null||set.length<2)return;var dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>50)show(at+(dx<0?1:-1));x0=null});
})();
