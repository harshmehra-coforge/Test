// main.js: SPA logic for API calls and UI updates

// Quote Form
const quoteForm = document.getElementById('quote-form');
const quoteResult = document.getElementById('quote-result');
quoteForm.onsubmit = async (e) => {
    e.preventDefault();
    const data = {
        applicant_name: document.getElementById('applicant_name').value,
        state: document.getElementById('state').value,
        coverage_amount: parseFloat(document.getElementById('coverage_amount').value),
        term_years: parseInt(document.getElementById('term_years').value)
    };
    const res = await fetch('/quote/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    });
    const result = await res.json();
    quoteResult.innerText = res.ok ? `Quote ID: ${result.id}, Rate: $${result.rate}, Status: ${result.status}` : result.detail;
};

// Policy Form
const policyForm = document.getElementById('policy-form');
const policyResult = document.getElementById('policy-result');
policyForm.onsubmit = async (e) => {
    e.preventDefault();
    const data = { quote_id: parseInt(document.getElementById('quote_id').value) };
    const res = await fetch('/policy/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    });
    const result = await res.json();
    policyResult.innerText = res.ok ? `Policy ID: ${result.id}, Number: ${result.policy_number}, Status: ${result.status}` : result.detail;
};

// Claim Form
const claimForm = document.getElementById('claim-form');
const claimResult = document.getElementById('claim-result');
claimForm.onsubmit = async (e) => {
    e.preventDefault();
    const data = {
        policy_id: parseInt(document.getElementById('policy_id').value),
        loss_type: document.getElementById('loss_type').value,
        description: document.getElementById('description').value
    };
    const res = await fetch('/claim/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    });
    const result = await res.json();
    claimResult.innerText = res.ok ? `Claim ID: ${result.id}, Status: ${result.status}` : result.detail;
};
