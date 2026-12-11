import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { ProtectedRoute, defaultRouteForRole } from "./components/ProtectedRoute";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { KitchenDashboard } from "./pages/kitchen/KitchenDashboard";
import { LoginPage } from "./pages/LoginPage";
import { OfficeDashboard } from "./pages/office/OfficeDashboard";
import { OwnerDashboard } from "./pages/owner/OwnerDashboard";

function RootRedirect() {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm text-slate-600">
        Loading Annapoorna Tiffin Centre...
      </div>
    );
  }
  return <Navigate to={user ? defaultRouteForRole(user.role) : "/login"} replace />;
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route
            path="/office"
            element={
              <ProtectedRoute allowedRoles={["OFFICE"]}>
                <OfficeDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/kitchen"
            element={
              <ProtectedRoute allowedRoles={["KITCHEN", "OWNER"]}>
                <KitchenDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/owner"
            element={
              <ProtectedRoute allowedRoles={["OWNER"]}>
                <OwnerDashboard />
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<RootRedirect />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
