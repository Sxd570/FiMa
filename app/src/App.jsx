import { BrowserRouter as Router, Navigate, Route, Routes } from "react-router-dom";

import Auth from "./pages/auth/Auth";
import Layout from "./pages/layout/Layout";
import Dashboard from "./pages/dashboard/Dashboard";
import Transaction from "./pages/transaction/Transaction";
import Budget from "./pages/budget/Budget";
import Goal from "./pages/goal/Goal";

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/login" element={<Auth />} />
        <Route element={<Layout />}>
          <Route path="/overview" element={<Dashboard />} />
          <Route path="/transactions" element={<Transaction />} />
          <Route path="/budgets" element={<Budget />} />
          <Route path="/goals" element={<Goal />} />
        </Route>
        <Route path="*" element={<Navigate to="/overview" replace />} />
      </Routes>
    </Router>
  );
}

export default App;
