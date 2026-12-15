let currentSlide = 0;
const slides = () => Array.from(document.querySelectorAll(".slide"));
const dots = () => Array.from(document.querySelectorAll(".dot"));
function showSlide(index) {
  const all = slides();
  if (!all.length) return;
  currentSlide = (index + all.length) % all.length;
  all.forEach((slide, i) => slide.classList.toggle("active", i === currentSlide));
  dots().forEach((dot, i) => dot.classList.toggle("active", i === currentSlide));
}
function moveSlide(direction) { showSlide(currentSlide + direction); }
if (slides().length) setInterval(() => showSlide(currentSlide + 1), 6000);
