const API_BASE = (() => {
  // Try using relative path when served through nginx reverse proxy
  if (window.location.hostname !== 'localhost' && window.location.hostname !== '127.0.0.1') {
    return '/api';
  }
  return 'http://localhost:8000';
})();
