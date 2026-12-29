
const API_URL = "/api";

const promptInput = document.getElementById("prompt");
const storyDisplay = document.getElementById("story");
const versionDisplay = document.getElementById("version");
const contributionsDisplay = document.getElementById("contributions");
const backendStatus = document.getElementById("backend-status");
const message = document.getElementById("message");
const loading = document.getElementById("loading");

const generateBtn = document.getElementById("generate-btn");
const continueBtn = document.getElementById("continue-btn");
const resetBtn = document.getElementById("reset-btn");


// Display success or error messages
function showMessage(text, type = "success") {
    message.textContent = text;
    message.className = type;
}


// Disable buttons during an operation
function setBusy(busy) {
    generateBtn.disabled = busy;
    continueBtn.disabled = busy;
    resetBtn.disabled = busy;
    promptInput.disabled = busy;
}


// Communicate with the backend
async function apiRequest(endpoint, method = "GET", body = null) {
    const options = {
        method: method,
        headers: {
            "Content-Type": "application/json"
        }
    };

    if (body !== null) {
        options.body = JSON.stringify(body);
    }

    const response = await fetch(API_URL + endpoint, options);

    if (!response.ok) {
        const error = await response.json().catch(() => ({}));

        throw new Error(
            typeof error.detail === "string"
                ? error.detail
                : `Request failed: HTTP ${response.status}`
        );
    }

    return await response.json();
}


// Check backend availability
async function checkHealth() {
    try {
        const data = await apiRequest("/health");

        if (data.status !== "online") {
            throw new Error("Backend unavailable");
        }

        backendStatus.textContent = "● Backend Online";
        backendStatus.style.color = "#86efac";

    } catch (error) {
        backendStatus.textContent = "● Backend Offline";
        backendStatus.style.color = "#fca5a5";
    }
}


// Display the current story
function displayStory(text, version) {
    storyDisplay.textContent =
        text.trim() || "Your story will appear here.";

    versionDisplay.textContent = version;
}


// Retrieve the existing story from Redis through the backend
async function loadStory() {
    const data = await apiRequest("/story");

    displayStory(data.text, data.version);
}


// Display individual agent contributions
function displayContributions(contributions) {
    contributionsDisplay.replaceChildren();

    if (!contributions.length) {
        contributionsDisplay.textContent =
            "Individual agent contributions will appear here after generation.";

        return;
    }

    contributions.forEach(agent => {
        const card = document.createElement("div");
        card.className = "contribution";

        const heading = document.createElement("h3");
        heading.textContent =
            `${agent.role} — Version ${agent.version}`;

        const paragraph = document.createElement("p");
        paragraph.textContent = agent.contribution;

        card.appendChild(heading);
        card.appendChild(paragraph);

        contributionsDisplay.appendChild(card);
    });
}


// Generate or continue a story
async function generateStory(continueExisting = false) {

    const prompt = continueExisting
        ? "Continue the existing story"
        : promptInput.value.trim();

    if (!prompt) {
        showMessage("Please enter a story prompt.", "error");
        return;
    }

    setBusy(true);
    loading.hidden = false;

    showMessage("The three agents are collaborating...");

    displayContributions([]);

    const startTime = performance.now();

    try {
        const data = await apiRequest(
            "/generate",
            "POST",
            { prompt: prompt }
        );

        displayStory(data.story, data.version);

        displayContributions(data.contributions);

        const duration =
            ((performance.now() - startTime) / 1000).toFixed(2);

        showMessage(
            `Story generated successfully in ${duration} seconds.`
        );

    } catch (error) {
        try {
            await loadStory();
        } catch (_) {
            // Preserve the original error message
        }

        showMessage(error.message, "error");

    } finally {
        loading.hidden = true;
        setBusy(false);
        checkHealth();
    }
}


// Reset the shared story
async function resetStory() {

    const confirmed = window.confirm(
        "Start a new story? This will delete the current shared story for everyone."
    );

    if (!confirmed) {
        return;
    }

    setBusy(true);

    try {
        const data = await apiRequest("/reset", "POST");

        displayStory(data.text, data.version);

        promptInput.value = "";

        displayContributions([]);

        showMessage("Story reset successfully. Enter a new prompt.");

    } catch (error) {
        showMessage(error.message, "error");

    } finally {
        setBusy(false);
        checkHealth();
    }
}


// Connect the buttons to their functions
generateBtn.addEventListener("click", () => {
    generateStory(false);
});

continueBtn.addEventListener("click", () => {
    generateStory(true);
});

resetBtn.addEventListener("click", resetStory);


// Initialise the frontend
async function initialise() {
    setBusy(true);

    await checkHealth();

    try {
        await loadStory();

    } catch (error) {
        showMessage(error.message, "error");

    } finally {
        setBusy(false);
    }
}

initialise();


// Check backend availability every 15 seconds
setInterval(checkHealth, 15000);
