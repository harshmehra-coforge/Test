// Navbar.js - Navigation header
import React from "react";
import { Link } from "react-router-dom";

const Navbar = () => (
  <nav aria-label="Main navigation">
    <ul>
      <li><Link to="/">Shorten</Link></li>
      <li><Link to="/dashboard">Dashboard</Link></li>
      <li><Link to="/analytics">Analytics</Link></li>
      <li><Link to="/admin">Admin</Link></li>
    </ul>
  </nav>
);

export default Navbar;
