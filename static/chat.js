function sendMessage() {
  const input = document.getElementById("userInput");
  const chatBox = document.getElementById("chat-box");

  const userMessage = input.value.trim();
  if (!userMessage) return;

  // Show user message in chat
  chatBox.innerHTML += `<p><strong>You:</strong> ${userMessage}</p>`;

  // Send to Flask
  fetch("/chat", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ message: userMessage }),
  })
    .then((response) => response.json())
    .then((data) => {

        if (data.reply === "Chat cleared!") {
        chatBox.innerHTML = ""; //  Actually clear the chat window
      }
      // Show bot reply
      chatBox.innerHTML += `<p><strong>Bot:</strong> ${data.reply}</p>`;
      chatBox.scrollTop = chatBox.scrollHeight;
    });

  // Clear input
  input.value = "";
}