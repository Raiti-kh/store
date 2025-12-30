document.addEventListener('DOMContentLoaded', function() {
    //  Control replies
    const replyBtns = document.querySelectorAll('.reply-btn');
    replyBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const targetId = btn.getAttribute('data-target');
            const box = document.getElementById(targetId);
            box.style.display = (box.style.display === 'block') ? 'none' : 'block'; //Showing and hiding boxes
        });
    });

    //  New comment form control
    const showFormBtn = document.getElementById('show-comment-form');
    const newCommentForm = document.getElementById('new-comment-form');

    if(showFormBtn && newCommentForm) {
        showFormBtn.addEventListener('click', function() {
            newCommentForm.style.display = (newCommentForm.style.display === 'block') ? 'none' : 'block';
        });
    }
});
