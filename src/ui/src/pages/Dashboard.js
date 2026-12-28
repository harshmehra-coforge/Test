// Dashboard.js - User URL dashboard
import React from "react";
import UrlTable from "../components/UrlTable";

const Dashboard = () => (
  <div>
    <h2>Your Shortened URLs</h2>
    <UrlTable />
    {/* TODO: Management actions, accessibility features */}
  </div>
);

export default Dashboard;
