/* Main JavaScript for Traffic System */

document.addEventListener('DOMContentLoaded', function() {
    // Password show / hide toggle functionality
    const togglePasswordBtns = document.querySelectorAll('.toggle-password-btn');
    togglePasswordBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const targetId = this.getAttribute('data-target');
            const inputField = document.getElementById(targetId);
            const icon = this.querySelector('i');
            
            if (inputField) {
                if (inputField.type === 'password') {
                    inputField.type = 'text';
                    icon.classList.remove('bi-eye');
                    icon.classList.add('bi-eye-slash');
                } else {
                    inputField.type = 'password';
                    icon.classList.remove('bi-eye-slash');
                    icon.classList.add('bi-eye');
                }
            }
        });
    });

    // Auto dismiss flash alerts after 6 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 6000);
    });

    // Evidence photo modal viewer setup
    const evidenceModal = document.getElementById('evidenceImageModal');
    if (evidenceModal) {
        evidenceModal.addEventListener('show.bs.modal', function(event) {
            const button = event.relatedTarget;
            const imgSrc = button.getAttribute('data-img-src');
            const caption = button.getAttribute('data-caption') || '';
            
            const modalImg = document.getElementById('evidenceModalImg');
            const modalCaption = document.getElementById('evidenceModalCaption');
            
            modalImg.src = imgSrc;
            modalCaption.textContent = caption;
        });
    }
});
