document.addEventListener('DOMContentLoaded', () => {
    const likeIcons = document.querySelectorAll('.like-btn');

    likeIcons.forEach(icon => {
        icon.addEventListener('click', async (event) => {
            event.preventDefault();

            const postId = icon.dataset.courseId;
            const url = icon.dataset.url;
            //Sending AJAX requests to Django
            try {
                const response = await fetch(url, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken'),
                    },
                    body: JSON.stringify({ course_id: postId })//turns into Jason and sends to django .
                });

                if (!response.ok) {
                    console.error('request error', response.status);
                    return;
                }
                //Convert server response from JSON to JS 
                const data = await response.json();

                if (data.added) {
                    icon.classList.remove('bi-heart');
                    icon.classList.add('bi-heart-fill');
                } else {
                    icon.classList.remove('bi-heart-fill');
                    icon.classList.add('bi-heart');
                }
            } catch (error) {
                console.error('server connect error', error);
            }
        });
    });
});

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {  // If the browser has cookies
        const cookies = document.cookie.split(';');  // Separates cookies with ;
        for (let i = 0; i < cookies.length; i++) { 
            const cookie = cookies[i].trim();//Remove extra space
            if (cookie.startsWith(name + '=')) { // If this cookie was the one you wanted
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1)); // Extracts the value after the =
                break;
            }
        }
    }
    return cookieValue;
}
