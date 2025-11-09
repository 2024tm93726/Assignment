import React from "react";
import ReactDOM from "react-dom/client";
import { createBrowserRouter, RouterProvider } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import App from "./pages/App";
import Login from "./pages/Login";
import EquipmentList from "./pages/EquipmentList";
import EquipmentDetail from "./pages/EquipmentDetail";
import MyLoans from "./pages/MyLoans";
import AdminEquipment from "./pages/AdminEquipment";
import AdminLoans from "./pages/AdminLoans";

const router = createBrowserRouter([
  { path: "/login", element: <Login /> },
  { path: "/", element: <App />, children: [
    { index: true, element: <EquipmentList/> },
    { path: "equipment/:id", element: <EquipmentDetail/> },
    { path: "my/loans", element: <MyLoans/> },
    { path: "admin/equipment", element: <AdminEquipment/> },
    { path: "admin/loans", element: <AdminLoans/> },
  ]}
]);

const qc = new QueryClient();
ReactDOM.createRoot(document.getElementById("root")).render(
  <QueryClientProvider client={qc}>
    <RouterProvider router={router}/>
  </QueryClientProvider>
);
