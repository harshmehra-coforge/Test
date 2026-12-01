"""Minimal no-build SPA shell for future customer-to-FNOL workflow screens."""
const output = document.querySelector("#output");
document.querySelector("#health").addEventListener("click", async () => {
  // TODO: replace with feature components/forms for BR-1 through BR-7.
  const response = await fetch("/health");
  output.textContent = JSON.stringify(await response.json(), null, 2);
});
