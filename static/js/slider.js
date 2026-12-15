let currentSlide=0;
const slides=()=>[...document.querySelectorAll('.slide')];
const dots=()=>[...document.querySelectorAll('.dot')];
function show(index){const items=slides();if(!items.length)return;currentSlide=(index+items.length)%items.length;items.forEach((item,i)=>item.classList.toggle('active',i===currentSlide));dots().forEach((dot,i)=>dot.classList.toggle('active',i===currentSlide));}
function slide(direction){show(currentSlide+direction);}
if(slides().length>1){window.setInterval(()=>show(currentSlide+1),6500);}
