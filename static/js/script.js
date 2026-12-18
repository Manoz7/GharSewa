// Sidebar Toggle

function sideBar() {
    const nav = document.querySelector('.sidebar');
    const burger = document.querySelector('.burger');
    const content = document.querySelector('.content');

    if (!nav || !burger || !content) {
        return;
    }

    const isActive = nav.classList.toggle('active');

    burger.classList.toggle('active', isActive);
    content.classList.toggle('active', isActive);
    content.classList.toggle('shrink', isActive);

    burger.setAttribute('aria-expanded', String(isActive));
}