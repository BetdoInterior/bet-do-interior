let active = 0;
const allSlides = () => [...document.querySelectorAll(".slide")];
const allDots = () => [...document.querySelectorAll(".dot")];
function setSlide(n) {
 const s=allSlides(); if(!s.length)return;
 active=(n+s.length)%s.length;
 s.forEach((el,i)=>el.classList.toggle("active",i===active));
 allDots().forEach((el,i)=>el.classList.toggle("active",i===active));
}
function stepSlide(d){setSlide(active+d);}
if(allSlides().length) setInterval(()=>setSlide(active+1),6500);
