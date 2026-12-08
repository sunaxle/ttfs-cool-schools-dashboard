(function () {
  'use strict';
  document.addEventListener('DOMContentLoaded', function () {
    var btn = document.getElementById('printOnePagerBtn');
    if (btn) {
      btn.addEventListener('click', function () {
        window.print();
      });
    }
  });
})();
