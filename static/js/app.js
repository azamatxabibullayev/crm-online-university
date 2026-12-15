(function () {
  var doc = document;
  var body = doc.body;
  var sidebar = doc.getElementById('sidebar');
  var scrim = doc.querySelector('[data-scrim]');
  var lastFocus = null;
  var focusable = 'a[href], button:not([disabled]), input, select, textarea, [tabindex]:not([tabindex="-1"])';

  function openDrawer() {
    if (!sidebar) return;
    lastFocus = doc.activeElement;
    sidebar.classList.add('is-open');
    if (scrim) scrim.hidden = false;
    body.classList.add('is-locked');
    var first = sidebar.querySelector(focusable);
    if (first) first.focus();
  }

  function closeDrawer() {
    if (!sidebar || !sidebar.classList.contains('is-open')) return;
    sidebar.classList.remove('is-open');
    if (scrim) scrim.hidden = true;
    body.classList.remove('is-locked');
    if (lastFocus) lastFocus.focus();
  }

  doc.querySelectorAll('[data-drawer-open]').forEach(function (button) {
    button.addEventListener('click', openDrawer);
  });
  doc.querySelectorAll('[data-drawer-close]').forEach(function (button) {
    button.addEventListener('click', closeDrawer);
  });
  if (scrim) scrim.addEventListener('click', closeDrawer);

  var desktop = window.matchMedia('(min-width: 1024px)');
  desktop.addEventListener('change', function (event) {
    if (event.matches) closeDrawer();
  });

  function closeMenus(except) {
    doc.querySelectorAll('[data-menu]').forEach(function (menu) {
      if (menu === except) return;
      var panel = menu.querySelector('[data-menu-panel]');
      var toggle = menu.querySelector('[data-menu-toggle]');
      if (panel && !panel.hidden) {
        panel.hidden = true;
        toggle.setAttribute('aria-expanded', 'false');
      }
    });
  }

  doc.addEventListener('click', function (event) {
    var toggle = event.target.closest('[data-menu-toggle]');
    if (toggle) {
      var menu = toggle.closest('[data-menu]');
      var panel = menu.querySelector('[data-menu-panel]');
      closeMenus(menu);
      panel.hidden = !panel.hidden;
      toggle.setAttribute('aria-expanded', panel.hidden ? 'false' : 'true');
      return;
    }
    if (!event.target.closest('[data-menu]')) closeMenus(null);
    var close = event.target.closest('[data-alert-close]');
    if (close) close.closest('[data-alert]').remove();
  });

  doc.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') {
      closeMenus(null);
      closeDrawer();
      return;
    }
    if (event.key === 'Tab' && sidebar && sidebar.classList.contains('is-open')) {
      var items = Array.prototype.filter.call(sidebar.querySelectorAll(focusable), function (el) {
        return el.offsetParent !== null;
      });
      if (!items.length) return;
      var first = items[0];
      var last = items[items.length - 1];
      if (event.shiftKey && doc.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && doc.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }
  });

  doc.querySelectorAll('[data-mark-all]').forEach(function (button) {
    button.addEventListener('click', function () {
      var value = button.getAttribute('data-mark-all');
      doc.querySelectorAll('input[type="radio"][value="' + value + '"]').forEach(function (radio) {
        radio.checked = true;
      });
    });
  });

  doc.querySelectorAll('.table-wrap:not(.table-wrap--scroll) table').forEach(function (table) {
    var labels = Array.prototype.map.call(table.querySelectorAll('thead th'), function (th) {
      return th.textContent.trim();
    });
    table.querySelectorAll('tbody tr').forEach(function (row) {
      Array.prototype.forEach.call(row.children, function (cell, index) {
        if (cell.tagName === 'TD' && !cell.classList.contains('row-actions') && labels[index] && !cell.hasAttribute('data-label')) {
          cell.setAttribute('data-label', labels[index]);
        }
      });
    });
  });

  doc.querySelectorAll('.table-wrap--scroll').forEach(function (wrap) {
    function update() {
      wrap.classList.toggle('has-more-left', wrap.scrollLeft > 2);
      wrap.classList.toggle('has-more-right', wrap.scrollLeft + wrap.clientWidth < wrap.scrollWidth - 2);
    }
    wrap.addEventListener('scroll', update, { passive: true });
    window.addEventListener('resize', update);
    update();
  });

  var narrow = window.matchMedia('(max-width: 639.98px)');
  doc.querySelectorAll('.page-actions').forEach(function (actions) {
    var items = Array.prototype.slice.call(actions.children);
    if (items.length < 3) return;
    var extra = items.slice(1);
    var menu = doc.createElement('div');
    menu.className = 'menu page-actions__more';
    menu.setAttribute('data-menu', '');
    menu.hidden = true;
    var toggle = doc.createElement('button');
    toggle.type = 'button';
    toggle.className = 'button button--secondary button--icon';
    toggle.setAttribute('data-menu-toggle', '');
    toggle.setAttribute('aria-haspopup', 'true');
    toggle.setAttribute('aria-expanded', 'false');
    toggle.setAttribute('aria-label', 'More actions');
    toggle.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#i-more"></use></svg>';
    var panel = doc.createElement('div');
    panel.className = 'popover';
    panel.setAttribute('data-menu-panel', '');
    panel.hidden = true;
    menu.appendChild(toggle);
    menu.appendChild(panel);
    actions.appendChild(menu);

    function place() {
      if (narrow.matches) {
        extra.forEach(function (item) { panel.appendChild(item); });
        menu.hidden = false;
      } else {
        extra.forEach(function (item) { actions.insertBefore(item, menu); });
        menu.hidden = true;
        panel.hidden = true;
      }
    }
    narrow.addEventListener('change', place);
    place();
  });

  doc.querySelectorAll('[data-tabs]').forEach(function (group) {
    var tabs = Array.prototype.slice.call(group.querySelectorAll('[data-tab]'));
    var panels = Array.prototype.slice.call(group.querySelectorAll('[data-panel]'));

    function show(name, focus) {
      tabs.forEach(function (tab) {
        var on = tab.getAttribute('data-tab') === name;
        tab.setAttribute('aria-selected', on ? 'true' : 'false');
        tab.tabIndex = on ? 0 : -1;
        if (on && focus) tab.focus();
      });
      panels.forEach(function (panel) {
        panel.hidden = panel.getAttribute('data-panel') !== name;
      });
    }

    tabs.forEach(function (tab, index) {
      tab.addEventListener('click', function () { show(tab.getAttribute('data-tab'), false); });
      tab.addEventListener('keydown', function (event) {
        var next = null;
        if (event.key === 'ArrowRight') next = tabs[(index + 1) % tabs.length];
        if (event.key === 'ArrowLeft') next = tabs[(index - 1 + tabs.length) % tabs.length];
        if (next) {
          event.preventDefault();
          show(next.getAttribute('data-tab'), true);
        }
      });
    });

    var initial = group.querySelector('[data-tab][data-default]') || tabs[0];
    if (initial) show(initial.getAttribute('data-tab'), false);
  });
})();
