import { useState, useEffect } from 'react';

export function useToast() {
  const [toasts, setToasts] = useState([]);

  const showToast = (message, type = 'info', duration = 3000) => {
    const id = Date.now();
    const newToast = {
      id,
      message,
      type,
      duration
    };
    
    setToasts(prev => [...prev, newToast]);
    
    // Auto remove after duration
    setTimeout(() => {
      setToasts(prev => prev.filter(toast => toast.id !== id));
    }, duration);
  };

  const removeToast = (id) => {
    setToasts(prev => prev.filter(toast => toast.id !== id));
  };

  const toast = {
    success: (message, duration) => showToast(message, 'success', duration || 3000),
    error: (message, duration) => showToast(message, 'error', duration || 5000),
    warning: (message, duration) => showToast(message, 'warning', duration || 4000),
    info: (message, duration) => showToast(message, 'info', duration || 3000)
  };

  return {
    toasts,
    toast,
    removeToast
  };
}