const botao = document.querySelector('.menu-botao');
document.documentElement.classList.add('js');
botao.addEventListener('click', () => {
  const aberto = botao.getAttribute('aria-expanded') === 'true';
  botao.setAttribute('aria-expanded', String(!aberto));
});
