(function () {
  var topbar = document.querySelector('.topbar');
  var toggle = document.querySelector('.nav-toggle');
  if (topbar && toggle) {
    toggle.addEventListener('click', function () {
      var open = topbar.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  document.querySelectorAll('[data-mark-all]').forEach(function (button) {
    button.addEventListener('click', function () {
      var value = button.getAttribute('data-mark-all');
      document.querySelectorAll('input[type="radio"][value="' + value + '"]').forEach(function (radio) {
        radio.checked = true;
      });
    });
  });
})();
