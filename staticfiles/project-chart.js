const chartToggle = document.getElementById("rating-chart-toggle");
const ratingChart = document.getElementById("rating-chart");

if (chartToggle && ratingChart) {
    chartToggle.hidden = false;
    chartToggle.addEventListener("click", () => {
        const isExpanded = chartToggle.getAttribute("aria-expanded") === "true";
        ratingChart.hidden = isExpanded;
        chartToggle.setAttribute("aria-expanded", String(!isExpanded));
        chartToggle.textContent = isExpanded ? "Show graph" : "Hide graph";
    });
}
