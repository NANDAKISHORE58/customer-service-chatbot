// Initialize chat with welcome message
document.addEventListener('DOMContentLoaded', function() {
    const welcomeMessage = document.querySelector('.bot-message');
    welcomeMessage.style.display = 'block';
});

function sendMessage() {
    const userInput = document.getElementById("user-input").value;
    if (!userInput.trim()) return;

    const chatMessages = document.getElementById("chat-messages");
    chatMessages.innerHTML += `<div class="user-message"><strong>You:</strong> ${userInput}</div>`;

    // Clear suggestions from previous message
    document.getElementById("suggestions").innerHTML = "";

    fetch("/get_response", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ message: userInput })
    })
    .then(response => response.json())
    .then(data => {
        chatMessages.innerHTML += `<div class="bot-message"><strong>Bot:</strong> ${data.response}</div>`;

        // Display suggestions if they exist
        const suggestionsContainer = document.getElementById("suggestions");
        if (data.suggestions && data.suggestions.length > 0) {
            const suggestionsList = document.createElement("ul");
            suggestionsList.className = "suggestions-list";

            data.suggestions.forEach(suggestion => {
                const item = document.createElement("li");
                item.innerHTML = `<button class="suggestion-btn" onclick="sendSuggestion('${suggestion}')">${suggestion}</button>`;
                suggestionsList.appendChild(item);
            });

            suggestionsContainer.appendChild(suggestionsList);
        }
    })
    .catch(error => {
        console.error("Error:", error);
        chatMessages.innerHTML += `<div class="bot-message"><strong>Bot:</strong> Sorry, something went wrong. Please try again.</div>`;
    });

    // Clear the input field
    document.getElementById("user-input").value = "";

    // Scroll to bottom of chat
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function sendSuggestion(suggestion) {
    document.getElementById("user-input").value = suggestion;
    sendMessage();
}

// Allow Enter key to send message
document.getElementById("user-input").addEventListener("keypress", function(e) {
    if (e.key === "Enter") {
        sendMessage();
    }
});