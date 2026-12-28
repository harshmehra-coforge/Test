// UrlForm.js - Accessible URL input form
import React from "react";

const UrlForm = () => (
  <form aria-label="URL Shortener Form">
    <input type="url" placeholder="Enter URL" aria-label="URL input" />
    <button type="submit">Shorten</button>
    {/* TODO: Error/success accessible feedback */}
  </form>
);

export default UrlForm;
