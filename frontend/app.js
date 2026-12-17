
const API_URL = "http://127.0.0.1:8000";

// Find the HTML elements
const paymentForm = document.getElementById("payment-form");
const apiMessage = document.getElementById("api-message");

// Listen for form submission
paymentForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    // Collect values from the form
    const paymentData = {
        payment_id: document.getElementById("payment-id").value,
        user_id: Number(document.getElementById("user-id").value),
        amount: Number(document.getElementById("amount").value)
    };

    // Generate an idempotency key for this request
    const idempotencyKey = crypto.randomUUID();

    try {
        // Send HTTP POST request to FastAPI
        const response = await fetch(`${API_URL}/payments`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Idempotency-Key": idempotencyKey
            },
            body: JSON.stringify(paymentData)
        });

        // Read the response
        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Payment creation failed");
        }

        apiMessage.textContent = JSON.stringify(result, null, 2);

    } catch (error) {
        apiMessage.textContent = `Error: ${error.message}`;
    }

    
});

const lookupForm = document.getElementById("lookup-form");
const paymentResult = document.getElementById("payment-result");

lookupForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const paymentId = document.getElementById("lookup-id").value.trim();

    try {
        const response = await fetch(
            `${API_URL}/payments/${encodeURIComponent(paymentId)}`
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Payment not found");
        }

        displayPayment(result);;

    } catch (error) {
        paymentResult.textContent = `Error: ${error.message}`;
    }
});

const successButton = document.getElementById("success-button");
const failureButton = document.getElementById("failure-button");

async function updatePaymentStatus(status) {
    const paymentId = document.getElementById("lookup-id").value.trim();

    if (!paymentId) {
        apiMessage.textContent = "Enter a Payment ID first.";
        return;
    }

    const endpoint = status === "SUCCESS" ? "success" : "failure";

    try {
        const response = await fetch(
            `${API_URL}/payments/${encodeURIComponent(paymentId)}/${endpoint}`,
            {
                method: "PATCH"
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Status update failed");
        }

        apiMessage.textContent = JSON.stringify(result, null, 2);
       
        await loadTransactionHistory();

        // Refresh payment details after updating
        lookupForm.requestSubmit();

    } catch (error) {
        apiMessage.textContent = `Error: ${error.message}`;
    }
}

successButton.addEventListener("click", function() {
    updatePaymentStatus("SUCCESS");
});

failureButton.addEventListener("click", function() {
    updatePaymentStatus("FAILED");
});


function displayPayment(payment) {
    paymentResult.innerHTML = `
        <p><strong>Payment ID:</strong> ${payment.payment_id}</p>
        <p><strong>User ID:</strong> ${payment.user_id}</p>
        <p><strong>Amount:</strong> KSh ${payment.amount}</p>
        <p>
            <strong>Status:</strong>
            <span class="status status-${payment.status}">
                ${payment.status}
            </span>
        </p>
    `;

    const isProcessing = payment.status === "PROCESSING";

    successButton.disabled = !isProcessing;
    failureButton.disabled = !isProcessing;
}

let allPayments = [];
let currentStatusFilter = "ALL";
let currentSearchTerm = "";

function searchTransactions(query) {
    currentSearchTerm = query.toLowerCase().trim();
    applyFilters();
}

function applyFilters() {
    const filteredPayments = allPayments.filter(payment => {
        const matchesStatus =
            currentStatusFilter === "ALL" ||
            payment.status === currentStatusFilter;

        const matchesSearch =
            payment.payment_id.toLowerCase().includes(currentSearchTerm);

        return matchesStatus && matchesSearch;
    });

    displayTransactionHistory(filteredPayments);
}

function filterTransactions(status) {
    currentStatusFilter = status;
    applyFilters();
}
    

const transactionList = document.getElementById("transaction-list");
const searchInput = document.getElementById("transaction-search");

searchInput.addEventListener("input", function() {
    searchTransactions(searchInput.value);
});
const refreshHistoryButton = document.getElementById("refresh-history");
const statisticCards = document.querySelectorAll(
    ".stat-card[data-filter]"
);

statisticCards.forEach(card => {
    card.addEventListener("click", function() {
        const status = card.dataset.filter;

        filterTransactions(status);
    });
});


function updateStatistics(payments) {
    const total = payments.length;

    const successful = payments.filter(
        payment => payment.status === "SUCCESS"
    );

    const pending = payments.filter(
        payment => payment.status === "PROCESSING"
    );

    const failed = payments.filter(
        payment => payment.status === "FAILED"
    );

    const successfulValue = successful.reduce(
        (sum, payment) => sum + payment.amount,
        0
    );

    document.getElementById("total-transactions").textContent = total;

    document.getElementById("successful-transactions").textContent =
        successful.length;

    document.getElementById("pending-transactions").textContent =
        pending.length;

    document.getElementById("failed-transactions").textContent =
        failed.length;

    document.getElementById("successful-value").textContent =
        `KSh ${successfulValue.toLocaleString()}`;
}

function displayTransactionHistory(payments) {
    if (payments.length === 0) {
        transactionList.innerHTML = `
            <tr>
                <td colspan="4">No transactions found.</td>
            </tr>
        `;
        return;
    }

    transactionList.innerHTML = payments.map(payment => `
        <tr>
            <td>${payment.payment_id}</td>
            <td>${payment.user_id}</td>
            <td>KSh ${payment.amount}</td>
            <td>
                <span class="status status-${payment.status}">
                    ${payment.status}
                </span>
            </td>
        </tr>
    `).join("");
}

async function loadTransactionHistory() {
    transactionList.innerHTML = `
        <tr><td colspan="4">Loading transactions...</td></tr>
    `;

    try {
        const response = await fetch(`${API_URL}/payments`);

        if (!response.ok) {
            throw new Error("Could not load transactions");
        }

        const payments = await response.json();

        updateStatistics(payments);

        allPayments = payments;

displayTransactionHistory(allPayments);


    } catch (error) {
        transactionList.innerHTML = `
            <tr><td colspan="4">Error: ${error.message}</td></tr>
        `;
    }
}

refreshHistoryButton.addEventListener("click", loadTransactionHistory);

// Load transactions when the page opens
loadTransactionHistory();

