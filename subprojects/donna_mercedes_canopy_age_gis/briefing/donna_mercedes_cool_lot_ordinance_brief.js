(function () {
  'use strict';

  document.addEventListener('DOMContentLoaded', function () {
    var printBtns = document.querySelectorAll('[data-action="print-brief"]');
    for (var i = 0; i < printBtns.length; i++) {
      printBtns[i].addEventListener('click', function () {
        window.print();
      });
    }
  });
})();
