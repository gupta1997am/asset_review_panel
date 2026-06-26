document.addEventListener('DOMContentLoaded', () => {
    const buttons = document.querySelectorAll('.check');

    buttons.forEach(btn => {
        btn.addEventListener('click', () => {let row = JSON.parse(btn.dataset.row);
                fetch(
                    '/validate/',
                    {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken':
                                getCookie('csrftoken')
                        },
                        body: JSON.stringify(row)
                    }
                )
                    .then(res => res.json())
                    .then(data => {
                        alert(
                            JSON.stringify(data)
                        );
                    });
            });
    });
});

function getCookie(name) {
    let cookieValue = null;
    let cookies = document.cookie.split(';');

    cookies.forEach(cookie => {cookie = cookie.trim();
        if (cookie.startsWith(name + '=')) {
            cookieValue = cookie.substring(name.length + 1);
        }
    });
    return cookieValue;
}