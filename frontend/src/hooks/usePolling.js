import { useEffect, useRef, useState } from 'react';

export const usePolling = (callback, interval = 2000, enabled = true) => {
  const [isPolling, setIsPolling] = useState(enabled);
  const callbackRef = useRef(callback);

  useEffect(() => {
    callbackRef.current = callback;
  }, [callback]);

  useEffect(() => {
    setIsPolling(enabled);
    if (!enabled) return;

    // Run callback immediately
    callbackRef.current();

    const id = setInterval(() => {
      callbackRef.current();
    }, interval);

    return () => clearInterval(id);
  }, [interval, enabled]);

  return { isPolling };
};

export default usePolling;
