document.addEventListener('DOMContentLoaded', () => {

  const isTouch = 'ontouchstart' in window || navigator.maxTouchPoints > 0;

  // Starfield
  const canvas = document.getElementById('starfield');
  if (canvas) {
    const ctx = canvas.getContext('2d');
    let stars = [];
    let W, H;

    function resize() {
      W = canvas.width = window.innerWidth;
      H = canvas.height = window.innerHeight;
    }
    resize();
    window.addEventListener('resize', resize);

    const COUNT = 150;

    class Star {
      constructor() { this.reset(true); }
      reset(initial) {
        this.x = Math.random() * 2000 - 1000;
        this.y = Math.random() * 2000 - 1000;
        this.z = initial ? Math.random() * 800 : 800;
        this.speed = Math.random() * 12 + 5;
      }
      update() {
        this.z -= this.speed;
        if (this.z < 1) {
          this.x = Math.random() * 2000 - 1000;
          this.y = Math.random() * 2000 - 1000;
          this.z = 800;
        }
      }
      draw() {
        const px = (this.x / this.z) * 300 + W / 2;
        const py = (this.y / this.z) * 300 + H / 2;
        const s = Math.max(0.5, (1 - this.z / 800) * 4);
        const o = Math.max(0, Math.min(1, (1 - this.z / 800) * 1.2));
        if (px < 0 || px > W || py < 0 || py > H) return;
        ctx.beginPath();
        ctx.arc(px, py, s, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(255,255,255,${o})`;
        ctx.fill();
      }
    }

    for (let i = 0; i < COUNT; i++) stars.push(new Star());

    function animateStars() {
      ctx.clearRect(0, 0, W, H);
      stars.forEach(s => { s.update(); s.draw(); });
      requestAnimationFrame(animateStars);
    }
    animateStars();
  }

  if (!isTouch) {
    const cursor = document.querySelector('.cursor-follower');
    let mouseX = 0, mouseY = 0;
    let cursorX = 0, cursorY = 0;

    document.addEventListener('mousemove', (e) => {
      mouseX = e.clientX;
      mouseY = e.clientY;
    });

    function animateCursor() {
      cursorX += (mouseX - cursorX) * 0.08;
      cursorY += (mouseY - cursorY) * 0.08;
      cursor.style.left = cursorX + 'px';
      cursor.style.top = cursorY + 'px';
      requestAnimationFrame(animateCursor);
    }
    animateCursor();

    document.querySelectorAll('a, button, .feature-card, .member-card, .event-card, .discussion-card').forEach(el => {
      el.addEventListener('mouseenter', () => {
        cursor.style.width = '50px';
        cursor.style.height = '50px';
        cursor.style.borderColor = 'rgba(162, 155, 254, 0.6)';
      });
      el.addEventListener('mouseleave', () => {
        cursor.style.width = '30px';
        cursor.style.height = '30px';
        cursor.style.borderColor = 'rgba(108, 92, 231, 0.4)';
      });
    });
  } else {
    document.querySelector('.cursor-follower')?.remove();
  }

  // Navbar
  const navbar = document.querySelector('.navbar');
  window.addEventListener('scroll', () => {
    navbar.classList.toggle('scrolled', window.scrollY > 80);
  });

  // Counters
  const statNums = document.querySelectorAll('.stat-num');
  let counted = false;

  function animateCounters() {
    if (counted) return;
    const trigger = statNums[0]?.getBoundingClientRect().top;
    if (trigger < window.innerHeight - 100) {
      counted = true;
      statNums.forEach(el => {
        const target = parseInt(el.dataset.target);
        if (target === 0) { el.textContent = '0'; return; }
        const step = Math.max(1, Math.floor(target / 60));
        let current = 0;
        const interval = setInterval(() => {
          current += step;
          if (current >= target) { current = target; clearInterval(interval); }
          el.textContent = current;
        }, 2000 / (target / step));
      });
    }
  }

  window.addEventListener('scroll', animateCounters);
  animateCounters();

  // Scroll reveal
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.style.opacity = '1';
        entry.target.style.transform = 'translateY(0)';
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll('.feature-card, .member-card, .event-card, .discussion-card').forEach(el => {
    if (el.closest('.events-grid') || el.closest('.members-grid') || el.classList.contains('member-card-modern') || el.closest('.members-grid-modern')) return;
    el.style.opacity = '0';
    el.style.transform = 'translateY(20px)';
    el.style.transition = 'all 0.6s cubic-bezier(0.4, 0, 0.2, 1)';
    observer.observe(el);
  });

  // Hamburger
  const hamburger = document.querySelector('.hamburger');
  const hamburgerIcon = hamburger?.querySelector('i');
  const menuBackdrop = document.getElementById('menuBackdrop');

  function toggleMenu(force) {
    const isOpen = force !== undefined ? force : !hamburger?.classList.contains('active');
    hamburger?.classList.toggle('active', isOpen);
    document.querySelector('.nav-links')?.classList.toggle('open', isOpen);
    if (menuBackdrop) menuBackdrop.classList.toggle('open', isOpen);
    document.body.classList.toggle('menu-open', isOpen);
    if (hamburgerIcon) {
      hamburgerIcon.className = isOpen ? 'fas fa-times' : 'fas fa-bars';
    }
  }

  hamburger?.addEventListener('click', () => toggleMenu());
  menuBackdrop?.addEventListener('click', () => toggleMenu(false));

  function closeMenu() {
    toggleMenu(false);
  }

  // Smooth scroll for same-page anchors
  document.querySelectorAll('a[href^="#"]').forEach(a => {
    a.addEventListener('click', (e) => {
      e.preventDefault();
      const target = document.querySelector(a.getAttribute('href'));
      if (target) target.scrollIntoView({ behavior: 'smooth' });
      closeMenu();
    });
  });

  // ---- JOIN MODAL ----
  const joinModal = document.getElementById('joinModal');
  const joinCloseBtn = document.getElementById('modalClose');

  function openJoinModal() {
    if (!joinModal) return;
    joinModal.classList.add('open');
    document.body.style.overflow = 'hidden';
  }

  function closeJoinModal() {
    joinModal.classList.remove('open');
    document.body.style.overflow = '';
  }

  document.querySelectorAll('.btn-primary, .btn-outline, .btn-play').forEach(btn => {
    if (btn.type === 'submit') return;
    if (btn.closest('a')) return;
    const text = btn.textContent.trim();
    if (/Join Free|Get Started|Join Us|Apply Now/i.test(text)) {
      btn.addEventListener('click', openJoinModal);
    }
    if (/See Events/i.test(text)) {
      btn.addEventListener('click', () => {
        window.location.href = '/events';
      });
    }
    if (/Learn More/i.test(text)) {
      btn.addEventListener('click', () => {
        window.location.href = '/about';
      });
    }
  });

  joinCloseBtn?.addEventListener('click', closeJoinModal);
  document.getElementById('closeAfterJoin')?.addEventListener('click', closeJoinModal);
  joinModal?.addEventListener('click', (e) => { if (e.target === joinModal) closeJoinModal(); });

  // ---- RSVP ----
  const rsvpModal = document.getElementById('rsvpModal');
  const rsvpForm = document.getElementById('rsvpForm');
  const rsvpSuccess = document.getElementById('rsvpSuccess');

  function openRsvpModal(eventId, eventTitle) {
    if (!rsvpModal) return;
    document.getElementById('rsvpEventTitle').textContent = eventTitle;
    document.getElementById('rsvpEventId').value = eventId;
    if (rsvpForm) rsvpForm.style.display = 'block';
    if (rsvpSuccess) rsvpSuccess.style.display = 'none';
    rsvpModal.classList.add('open');
    document.body.style.overflow = 'hidden';
  }

  function closeRsvpModal() {
    rsvpModal.classList.remove('open');
    document.body.style.overflow = '';
  }

  document.querySelectorAll('.btn-primary, .btn-outline, .btn-play').forEach(btn => {
    if (btn.type === 'submit') return;
    if (btn.closest('a')) return;
    const text = btn.textContent.trim();
    if (/^RSVP/i.test(text)) {
      btn.addEventListener('click', (e) => {
        const eventCard = btn.closest('.event-card');
        if (!eventCard) return;
        const title = eventCard.querySelector('.event-card-title')?.textContent || eventCard.querySelector('.event-info h3')?.textContent || 'Event';
        const googleFormUrl = window.rsvpGoogleFormUrl || '';
        if (googleFormUrl) {
          const url = googleFormUrl + (googleFormUrl.includes('?') ? '&' : '?') + 'entry=' + encodeURIComponent(title);
          window.open(url, '_blank');
          return;
        }
        const eventId = eventCard.dataset.eventId || '';
        openRsvpModal(eventId, title);
      });
    }
  });

  document.getElementById('rsvpModalClose')?.addEventListener('click', closeRsvpModal);
  document.getElementById('closeRsvpSuccess')?.addEventListener('click', closeRsvpModal);
  rsvpModal?.addEventListener('click', (e) => { if (e.target === rsvpModal) closeRsvpModal(); });

  rsvpForm?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const submitBtn = rsvpForm.querySelector('.form-submit');
    const name = document.getElementById('rsvpName').value.trim();
    const email = document.getElementById('rsvpEmail').value.trim();
    const phone = document.getElementById('rsvpPhone').value.trim();
    const eventId = document.getElementById('rsvpEventId').value;
    const eventTitle = document.getElementById('rsvpEventTitle').textContent;

    if (!name) { showError(document.getElementById('rsvpName'), 'Please enter your name'); return; }
    if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { showError(document.getElementById('rsvpEmail'), 'Please enter a valid email'); return; }

    submitBtn?.classList.add('loading');

    try {
      const formData = new FormData();
      formData.append('full_name', name);
      formData.append('email', email);
      formData.append('phone', phone);
      formData.append('event_id', eventId);
      formData.append('event_title', eventTitle);

      const res = await fetch('/rsvp', { method: 'POST', body: formData });
      if (!res.ok) throw new Error('Server error');
      const data = await res.json();
      if (!data.success) throw new Error(data.message || 'RSVP failed');
    } catch (err) {
      submitBtn?.classList.remove('loading');
      showError(document.getElementById('rsvpName'), err.message || 'Failed to submit RSVP. Please try again.');
      return;
    }

    submitBtn?.classList.remove('loading');
    if (rsvpForm) rsvpForm.style.display = 'none';
    if (rsvpSuccess) rsvpSuccess.style.display = 'block';
  });

  // ---- GLOBAL MODAL CLOSE ----
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      closeJoinModal();
      closeRsvpModal();
    }
  });

  function showError(input, message) {
    input.classList.add('error');
    const existing = document.querySelector('.error-toast');
    if (existing) existing.remove();
    const toast = document.createElement('div');
    toast.className = 'error-toast';
    toast.textContent = message;
    document.body.appendChild(toast);
    requestAnimationFrame(() => toast.classList.add('show'));
    setTimeout(() => { toast.classList.remove('show'); setTimeout(() => toast.remove(), 400); }, 3500);
  }

  console.log('%cNextGen Data Minds', 'font-size:24px;font-weight:bold;background:linear-gradient(135deg,#6c5ce7,#fd79a8);-webkit-background-clip:text;-webkit-text-fill-color:transparent;');
  console.log('%cBuilt with passion by the Data Minds team', 'color:#a0a0b8;font-size:14px;');
});
