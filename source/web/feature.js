// The issued film stays local until the visitor asks for a YouTube screening.
(() => {
  'use strict';
  const stage = document.getElementById('fh-stage');
  const theatre = document.getElementById('fh-theatre');
  const youtube = document.getElementById('fh-youtube');
  const swap = document.getElementById('fh-switch');
  const local = document.getElementById('fh-print').content.querySelector('video');
  const ticket = document.getElementById('fh-ticket');
  const id = new URL(youtube.href).searchParams.get('v');

  function clear() {
    const movie = stage.querySelector('video');
    if (movie) {
      movie.pause();
      movie.removeAttribute('src');
      movie.load();
    }
    stage.replaceChildren();
    stage.removeAttribute('data-player');
    swap.href = local.src;
    swap.textContent = 'Play MP4';
  }

  function screen(useFile) {
    clear();
    if (theatre && !theatre.open) {
      document.querySelector('#decision[open]')?.close();
      theatre.showModal();
    }
    stage.dataset.player = useFile ? 'mp4' : 'youtube';
    swap.textContent = useFile ? 'Use embed' : 'Play MP4';
    swap.href = useFile ? youtube.href : local.src;
    if (useFile) {
      const movie = local.cloneNode(true);
      movie.addEventListener('ended', () => document.dispatchEvent(new Event('fh:watched')));
      stage.append(movie);
      movie.focus({preventScroll:true});
      movie.play().catch(() => { /* The native player has a play control. */ });
    } else {
      const frame = document.createElement('iframe');
      frame.title = 'Fathoms High by Astra on YouTube';
      frame.referrerPolicy = 'strict-origin-when-cross-origin';
      frame.allow = 'autoplay; encrypted-media; fullscreen; picture-in-picture; web-share';
      frame.allowFullscreen = true;
      frame.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&playsinline=1&rel=0';
      stage.append(frame);
      frame.focus({preventScroll:true});
    }
  }

  function bind(link, run) {
    link.addEventListener('click', event => {
      if (event.defaultPrevented || event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      run();
    });
  }

  bind(swap, () => screen(stage.dataset.player !== 'mp4'));
  if (theatre) {
    for (const link of document.querySelectorAll('a[data-feature]')) {
      link.setAttribute('aria-haspopup', 'dialog');
      bind(link, () => screen(false));
    }
    document.getElementById('fh-close').addEventListener('click', () => theatre.close());
    theatre.addEventListener('click', event => {
      if (event.target !== theatre) return;
      const box = theatre.getBoundingClientRect();
      if (event.clientX < box.left || event.clientX > box.right ||
          event.clientY < box.top || event.clientY > box.bottom) theatre.close();
    });
    theatre.addEventListener('close', () => { if (!theatre.open) clear(); });
    window.addEventListener('popstate', () => { if (theatre.open) theatre.close(); });
  } else {
    bind(ticket, () => screen(false));
    document.addEventListener('keydown', event => {
      if (event.code === 'Space' && !event.defaultPrevented && !event.repeat &&
          (event.target === ticket || event.target === document.body) && ticket.isConnected) {
        event.preventDefault();
        screen(false);
      }
    });
  }
  window.addEventListener('pagehide', () => {
    if (theatre?.open) theatre.close();
    clear();
    if (ticket) stage.append(ticket);
  });
})();
