// Simple hook wrapper for consuming the AuthContext.
import { useAuthContext } from '../context/AuthContext';

export const useAuth = () => {
  return useAuthContext();
};

