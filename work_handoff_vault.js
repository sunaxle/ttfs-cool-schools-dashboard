/**
 * One-Click Clipboard Helper for Work Computer Document & Copy-Text Vault
 * Zero-PII, Zero-Login Static Handoff Page
 */
(function () {
  'use strict';

  document.addEventListener('DOMContentLoaded', function () {
    var buttons = document.querySelectorAll('.copy-btn[data-copy-target]');
    buttons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var targetId = btn.getAttribute('data-copy-target');
        var pre = targetId ? document.getElementById(targetId) : null;
        if (!pre) return;
        var text = pre.textContent || '';
        var toast = btn.parentElement ? btn.parentElement.querySelector('.toast-msg') : null;

        function showCopied() {
          if (!toast) return;
          toast.style.display = 'inline';
          setTimeout(function () {
            toast.style.display = 'none';
          }, 2600);
        }

        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(showCopied).catch(showCopied);
        } else {
          var ta = document.createElement('textarea');
          ta.value = text;
          document.body.appendChild(ta);
          ta.select();
          try {
            document.execCommand('copy');
          } catch (e) {
            /* ignore */
          }
          document.body.removeChild(ta);
          showCopied();
        }
      });
    });
  });
})();
