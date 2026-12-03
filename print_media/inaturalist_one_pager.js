(function () {
  'use strict';

  document.addEventListener('DOMContentLoaded', function () {
    ['printOnePagerBtn', 'printLabGuideBtn'].forEach(function (id) {
      var btn = document.getElementById(id);
      if (btn) {
        btn.addEventListener('click', function () {
          window.print();
        });
      }
    });
  });
})();
