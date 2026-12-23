// Chart.js helper functions for Personal Expense Tracker - India

// Format numbers in Indian Rupee format for chart axes and tooltips
function formatINR(value) {
    const number = Number(value) || 0;
    return "₹" + number.toLocaleString("en-IN", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2,
    });
}

// Show a clean message when there is no data for a chart
function toggleEmptyState(canvasId, emptyId, hasData) {
    const canvas = document.getElementById(canvasId);
    const emptyBox = document.getElementById(emptyId);
    if (!canvas || !emptyBox) return;

    if (hasData) {
        canvas.style.display = "block";
        emptyBox.style.display = "none";
    } else {
        canvas.style.display = "none";
        emptyBox.style.display = "flex";
    }
}

// Palette matching the green and purple theme
const PIE_COLORS = [
    "#7c3aed",
    "#16a34a",
    "#a855f7",
    "#22c55e",
    "#6366f1",
    "#10b981",
    "#ec4899",
    "#f59e0b",
    "#06b6d4",
];

// Fetch chart data from Flask (/api/chart-data) and draw all three charts
async function loadExpenseCharts(month = "") {
    const url = month ? `/api/chart-data?month=${encodeURIComponent(month)}` : "/api/chart-data";

    try {
        const response = await fetch(url);
        const data = await response.json();

        drawCategoryPieChart(data.pie);
        drawIncomeExpenseBarChart(data.bar);
        drawExpenseTrendLineChart(data.line);
    } catch (error) {
        console.error("Could not load chart data:", error);
    }
}

// 1. Pie Chart: Category-wise expense distribution
function drawCategoryPieChart(pieData) {
    const canvas = document.getElementById("categoryPieChart");
    if (!canvas) return;

    const hasData = pieData && pieData.labels && pieData.labels.length > 0;
    toggleEmptyState("categoryPieChart", "pieEmptyState", hasData);
    if (!hasData) return;

    new Chart(canvas, {
        type: "pie",
        data: {
            labels: pieData.labels,
            datasets: [
                {
                    data: pieData.values,
                    backgroundColor: PIE_COLORS.slice(0, pieData.labels.length),
                    borderColor: "#ffffff",
                    borderWidth: 2,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: "bottom",
                    labels: {
                        boxWidth: 12,
                        padding: 12,
                    },
                },
                tooltip: {
                    callbacks: {
                        label: function (context) {
                            return ` ${context.label}: ${formatINR(context.raw)}`;
                        },
                    },
                },
            },
        },
    });
}

// 2. Bar Chart: Monthly income vs monthly expenses
function drawIncomeExpenseBarChart(barData) {
    const canvas = document.getElementById("incomeExpenseBarChart");
    if (!canvas) return;

    const hasData = barData && barData.labels && barData.labels.length > 0;
    toggleEmptyState("incomeExpenseBarChart", "barEmptyState", hasData);
    if (!hasData) return;

    new Chart(canvas, {
        type: "bar",
        data: {
            labels: barData.labels,
            datasets: [
                {
                    label: "Income",
                    data: barData.income,
                    backgroundColor: "#16a34a",
                    borderRadius: 6,
                    maxBarThickness: 42,
                },
                {
                    label: "Expenses",
                    data: barData.expenses,
                    backgroundColor: "#7c3aed",
                    borderRadius: 6,
                    maxBarThickness: 42,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function (value) {
                            return "₹" + Number(value).toLocaleString("en-IN");
                        },
                    },
                },
            },
            plugins: {
                legend: {
                    position: "top",
                },
                tooltip: {
                    callbacks: {
                        label: function (context) {
                            return ` ${context.dataset.label}: ${formatINR(context.raw)}`;
                        },
                    },
                },
            },
        },
    });
}

// 3. Line Chart: Monthly expense trend
function drawExpenseTrendLineChart(lineData) {
    const canvas = document.getElementById("expenseTrendLineChart");
    if (!canvas) return;

    const hasData = lineData && lineData.labels && lineData.labels.length > 0;
    toggleEmptyState("expenseTrendLineChart", "lineEmptyState", hasData);
    if (!hasData) return;

    new Chart(canvas, {
        type: "line",
        data: {
            labels: lineData.labels,
            datasets: [
                {
                    label: "Monthly Expenses",
                    data: lineData.expenses,
                    borderColor: "#7c3aed",
                    backgroundColor: "rgba(124, 58, 237, 0.14)",
                    borderWidth: 3,
                    pointBackgroundColor: "#16a34a",
                    pointBorderColor: "#ffffff",
                    pointBorderWidth: 2,
                    pointRadius: 5,
                    fill: true,
                    tension: 0.3,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function (value) {
                            return "₹" + Number(value).toLocaleString("en-IN");
                        },
                    },
                },
            },
            plugins: {
                legend: {
                    position: "top",
                },
                tooltip: {
                    callbacks: {
                        label: function (context) {
                            return ` Expenses: ${formatINR(context.raw)}`;
                        },
                    },
                },
            },
        },
    });
}

// Automatically initialize charts if the page defines a chart-data month container
document.addEventListener("DOMContentLoaded", function () {
    const chartWrapper = document.getElementById("chartsPageMeta");
    if (chartWrapper) {
        const selectedMonth = chartWrapper.getAttribute("data-month") || "";
        loadExpenseCharts(selectedMonth);
    }
});

// Simple delete confirmation dialog
function confirmDelete(title) {
    return confirm(`Are you sure you want to delete "${title}"?`);
}
