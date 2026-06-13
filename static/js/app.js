// Auto-dismiss alerts
document.addEventListener('DOMContentLoaded', function () {
    setTimeout(function () {
        document.querySelectorAll('.alert.fade.show').forEach(function (el) {
            var bsAlert = bootstrap.Alert.getOrCreateInstance(el);
            bsAlert.close();
        });
    }, 5000);

    // Mobile sidebar toggle
    const toggler = document.querySelector('.navbar-toggler');
    const sidebar = document.querySelector('.crm-sidebar');
    if (toggler && sidebar) {
        const btn = document.createElement('button');
        btn.innerHTML = '<i class="fas fa-bars"></i>';
        btn.className = 'btn btn-sm btn-outline-light me-2 d-lg-none';
        btn.onclick = () => sidebar.classList.toggle('open');
        document.querySelector('.crm-navbar .container-fluid, .crm-navbar')?.prepend(btn);
    }
});
