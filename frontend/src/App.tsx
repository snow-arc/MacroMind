import { Navigate, Route, Routes } from 'react-router-dom';
import Layout from './components/Layout';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Foods from './pages/Foods';
import Scanner from './pages/Scanner';
import Workouts from './pages/Workouts';
import Strength from './pages/Strength';
import Analytics from './pages/Analytics';
import { isAuthed } from './lib/api';

function Protected({ children }: { children: JSX.Element }) {
  return isAuthed() ? children : <Navigate to="/login" replace />;
}
export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<Protected><Layout /></Protected>}>
        <Route index element={<Dashboard />} />
        <Route path="foods" element={<Foods />} />
        <Route path="scan" element={<Scanner />} />
        <Route path="workouts" element={<Workouts />} />
        <Route path="strength" element={<Strength />} />
        <Route path="analytics" element={<Analytics />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
