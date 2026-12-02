import { BrowserRouter as Router, Navigate, Route, Routes } from "react-router-dom";

import Auth from "./pages/auth/Auth";
import Dashboard from "./pages/dashboard/Dashboard";
import Homepage from "./pages/homepage/Homepage";
import Transaction from "./pages/transaction/Transaction";
import Budget from "./pages/budget/Budget";
import Goal from "./pages/goal/Goal";
import Penny from "./pages/penny/Penny";
import PrivateRoute from "./store/privateRoute";

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/login" element={<Auth />} />
        <Route
          element={
            <PrivateRoute>
              <Dashboard />
            </PrivateRoute>
          }
        >
          <Route path="/overview" element={<Homepage />} />
          <Route path="/transactions" element={<Transaction />} />
          <Route path="/budgets" element={<Budget />} />
          <Route path="/goals" element={<Goal />} />
          <Route path="/penny" element={<Penny />} />
        </Route>
        <Route path="*" element={<Navigate to="/overview" replace />} />
      </Routes>
    </Router>
  );
}

export default App;
