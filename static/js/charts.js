// Chart.js & UI helper functions for Personal Expense Tracker - India (Lavender Edition)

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

// Soft Lavender Theme palette for Chart.js
const LAVENDER_THEME = {
    primary: "#9575CD",
    secondary: "#B39DDB",
    light: "#EDE7F6",
    text: "#35264A",
    muted: "#827A91",
    success: "#66BB9A",
    danger: "#E57373",
    grid: "#EFEAF7",
};

const DOUGHNUT_COLORS = [
    "#9575CD",
    "#66BB9A",
    "#B39DDB",
    "#E57373",
    "#7E57C2",
    "#90CAF9",
    "#F4B183",
    "#CE93D8",
    "#80CBC4",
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

// 1. Doughnut Chart: Category-wise expense distribution
function drawCategoryPieChart(pieData) {
    const canvas = document.getElementById("categoryPieChart");
    if (!canvas) return;

    const hasData = pieData && pieData.labels && pieData.labels.length > 0;
    toggleEmptyState("categoryPieChart", "pieEmptyState", hasData);
    if (!hasData) return;

    new Chart(canvas, {
        type: "doughnut",
        data: {
            labels: pieData.labels,
            datasets: [
                {
                    data: pieData.values,
                    backgroundColor: DOUGHNUT_COLORS.slice(0, pieData.labels.length),
                    borderColor: "#FFFFFF",
                    borderWidth: 3,
                    hoverOffset: 8,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: "62%",
            plugins: {
                legend: {
                    position: "bottom",
                    labels: {
                        color: LAVENDER_THEME.text,
                        usePointStyle: true,
                        pointStyle: "circle",
                        boxWidth: 10,
                        padding: 14,
                        font: {
                            size: 12,
                            weight: "500",
                        },
                    },
                },
                tooltip: {
                    backgroundColor: LAVENDER_THEME.text,
                    titleColor: "#FFFFFF",
                    bodyColor: "#F8F6FC",
                    padding: 10,
                    cornerRadius: 10,
                    callbacks: {
                        label: function (context) {
                            const total = context.dataset.data.reduce((sum, v) => sum + Number(v), 0);
                            const pct = total > 0 ? ((Number(context.raw) / total) * 100).toFixed(1) : "0.0";
                            return ` ${context.label}: ${formatINR(context.raw)} (${pct}%)`;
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
                    backgroundColor: LAVENDER_THEME.success,
                    hoverBackgroundColor: "#4FA986",
                    borderRadius: 8,
                    borderSkipped: false,
                    maxBarThickness: 38,
                },
                {
                    label: "Expenses",
                    data: barData.expenses,
                    backgroundColor: LAVENDER_THEME.primary,
                    hoverBackgroundColor: "#7E57C2",
                    borderRadius: 8,
                    borderSkipped: false,
                    maxBarThickness: 38,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    grid: {
                        display: false,
                    },
                    ticks: {
                        color: LAVENDER_THEME.muted,
                        font: { size: 12 },
                    },
                },
                y: {
                    beginAtZero: true,
                    grid: {
                        color: LAVENDER_THEME.grid,
                    },
                    border: {
                        display: false,
                    },
                    ticks: {
                        color: LAVENDER_THEME.muted,
                        font: { size: 12 },
                        callback: function (value) {
                            return "₹" + Number(value).toLocaleString("en-IN");
                        },
                    },
                },
            },
            plugins: {
                legend: {
                    position: "top",
                    align: "end",
                    labels: {
                        color: LAVENDER_THEME.text,
                        usePointStyle: true,
                        pointStyle: "circle",
                        boxWidth: 9,
                        padding: 16,
                        font: {
                            size: 12,
                            weight: "500",
                        },
                    },
                },
                tooltip: {
                    backgroundColor: LAVENDER_THEME.text,
                    titleColor: "#FFFFFF",
                    bodyColor: "#F8F6FC",
                    padding: 10,
                    cornerRadius: 10,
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
                    borderColor: LAVENDER_THEME.primary,
                    backgroundColor: "rgba(149, 117, 205, 0.14)",
                    borderWidth: 3,
                    pointBackgroundColor: "#FFFFFF",
                    pointBorderColor: LAVENDER_THEME.primary,
                    pointBorderWidth: 3,
                    pointRadius: 5,
                    pointHoverRadius: 7,
                    fill: true,
                    tension: 0.35,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    grid: {
                        display: false,
                    },
                    ticks: {
                        color: LAVENDER_THEME.muted,
                        font: { size: 12 },
                    },
                },
                y: {
                    beginAtZero: true,
                    grid: {
                        color: LAVENDER_THEME.grid,
                    },
                    border: {
                        display: false,
                    },
                    ticks: {
                        color: LAVENDER_THEME.muted,
                        font: { size: 12 },
                        callback: function (value) {
                            return "₹" + Number(value).toLocaleString("en-IN");
                        },
                    },
                },
            },
            plugins: {
                legend: {
                    position: "top",
                    align: "end",
                    labels: {
                        color: LAVENDER_THEME.text,
                        usePointStyle: true,
                        pointStyle: "circle",
                        boxWidth: 9,
                        padding: 16,
                        font: {
                            size: 12,
                            weight: "500",
                        },
                    },
                },
                tooltip: {
                    backgroundColor: LAVENDER_THEME.text,
                    titleColor: "#FFFFFF",
                    bodyColor: "#F8F6FC",
                    padding: 10,
                    cornerRadius: 10,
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

// Show today's date in the top navigation bar (visual enhancement only)
function displayCurrentDate() {
    const dateEls = document.querySelectorAll(".js-current-date");
    if (!dateEls.length) return;

    const today = new Date();
    const formatted = today.toLocaleDateString("en-IN", {
        weekday: "long",
        day: "numeric",
        month: "long",
        year: "numeric",
    });
    dateEls.forEach((el) => {
        el.textContent = formatted;
    });
}

// Automatically initialize date and charts on page load
document.addEventListener("DOMContentLoaded", function () {
    displayCurrentDate();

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
