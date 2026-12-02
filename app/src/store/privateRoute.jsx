import { Navigate, useLocation } from "react-router-dom";
import { useApp } from "./appProvider";

/** Sends anyone who isn't logged in to /login, then back to where they were going. */
export default function PrivateRoute({ children }) {
  const { user } = useApp();
  const location = useLocation();

  if (!user) {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }
  return children;
}
