const form = document.querySelector('#search-form');

if (form) {
  const dateInput = document.querySelector('#planned-date');
  const timeInput = document.querySelector('#planned-time');
  const plannedAt = document.querySelector('#planned-at');

  if (dateInput) {
    dateInput.addEventListener('input', () => {
      const digits = dateInput.value.replace(/\D/g, '').slice(0, 8);
      if (digits.length >= 5) {
        dateInput.value = `${digits.slice(0, 2)}/${digits.slice(2, 4)}/${digits.slice(4)}`;
      } else if (digits.length >= 3) {
        dateInput.value = `${digits.slice(0, 2)}/${digits.slice(2)}`;
      } else {
        dateInput.value = digits;
      }
    });
  }

  form.addEventListener('submit', (event) => {
    const dateValue = dateInput?.value.trim() || '';
    const timeValue = timeInput?.value.trim() || '';

    dateInput?.setCustomValidity('');
    timeInput?.setCustomValidity('');

    if (!dateValue && !timeValue) {
      plannedAt.value = '';
      document.querySelector('#loading').hidden = false;
      return;
    }

    if (!dateValue || !timeValue) {
      event.preventDefault();
      const missing = !dateValue ? dateInput : timeInput;
      missing.setCustomValidity('Please enter both date and time.');
      missing.reportValidity();
      return;
    }

    const dateMatch = dateValue.match(/^(\d{2})\/(\d{2})\/(\d{4})$/);
    if (!dateMatch) {
      event.preventDefault();
      dateInput.setCustomValidity('Use MM/DD/YYYY, for example 11/29/2026.');
      dateInput.reportValidity();
      return;
    }

    const month = Number(dateMatch[1]);
    const day = Number(dateMatch[2]);
    const year = Number(dateMatch[3]);
    const check = new Date(year, month - 1, day);
    if (check.getFullYear() !== year || check.getMonth() !== month - 1 || check.getDate() !== day) {
      event.preventDefault();
      dateInput.setCustomValidity('Please enter a valid date.');
      dateInput.reportValidity();
      return;
    }

    let hour;
    let minute;
    const compact = timeValue.toUpperCase().replace(/\s/g, '');

    // Accept flexible examples such as 4:30 PM, 4:30PM, 16:30, 1630, or 430.
    const amPm = compact.match(/^([01]?\d|1[0-2])(?::?(\d{2}))?(AM|PM)$/);
    const clock24 = compact.match(/^([01]?\d|2[0-3]):([0-5]\d)$/);
    const digitsOnly = compact.match(/^([01]?\d|2[0-3])([0-5]\d)$/);

    if (amPm) {
      hour = Number(amPm[1]);
      minute = Number(amPm[2] || '0');
      if (hour === 12) hour = 0;
      if (amPm[3] === 'PM') hour += 12;
    } else if (clock24) {
      hour = Number(clock24[1]);
      minute = Number(clock24[2]);
    } else if (digitsOnly) {
      hour = Number(digitsOnly[1]);
      minute = Number(digitsOnly[2]);
    } else {
      event.preventDefault();
      timeInput.setCustomValidity('Enter a time such as 4:30 PM, 16:30, or 1630.');
      timeInput.reportValidity();
      return;
    }

    if (hour < 0 || hour > 23 || minute < 0 || minute > 59) {
      event.preventDefault();
      timeInput.setCustomValidity('Please enter a valid time.');
      timeInput.reportValidity();
      return;
    }

    plannedAt.value = `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}T${String(hour).padStart(2, '0')}:${String(minute).padStart(2, '0')}`;
    document.querySelector('#loading').hidden = false;
  });
}

const data = document.querySelector('#map-data');
if (data && window.L) {
  const spots = JSON.parse(data.textContent);
  const params = new URLSearchParams();
  if (data.dataset.theme) params.set('theme', data.dataset.theme);
  if (data.dataset.plannedAt) {
    params.set('planned_at', data.dataset.plannedAt);
    params.set('duration_minutes', data.dataset.duration || '60');
  }

  const map = L.map('map');
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors'
  }).addTo(map);

  spots.forEach((spot) => {
    if (typeof spot.latitude === 'number' && typeof spot.longitude === 'number') {
      const popup = `<strong>${spot.name}</strong>${spot.address ? `<br>${spot.address}` : ''}<br><a href="/spot/${spot.id}?${params.toString()}">View details</a>`;
      L.marker([spot.latitude, spot.longitude]).addTo(map).bindPopup(popup);
    }
  });

  const bounds = spots
    .filter((spot) => typeof spot.latitude === 'number' && typeof spot.longitude === 'number')
    .map((spot) => [spot.latitude, spot.longitude]);

  if (bounds.length) map.fitBounds(bounds, {padding: [30, 30]});
  else map.setView([47.6062, -122.3321], 11);
}
