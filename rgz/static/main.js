document.addEventListener('DOMContentLoaded', function () {
    const confirmForms = document.querySelectorAll('form[data-confirm]');
    for (const form of confirmForms) {
        form.addEventListener('submit', function (event) {
            const message = form.getAttribute('data-confirm') || 'Подтвердите действие';
            if (!window.confirm(message)) {
                event.preventDefault();
            }
        });
    }
});
