document.addEventListener('DOMContentLoaded', function () {
  const initBtn = document.getElementById('init-btn');
  const statusBadge = document.getElementById('status-badge');
  const initScreen = document.getElementById('init-screen');
  const chatView = document.getElementById('chat-view');
  const messagesDiv = document.getElementById('messages');
  const userInput = document.getElementById('user-input');
  const sendBtn = document.getElementById('send-btn');

  const API_BASE = 'http://localhost:8000';

  // --- Simple Markdown Parser ---
  function parseMarkdown(text) {
    let html = text
      // Bold
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      // Headers (### H3)
      .replace(/^### (.*$)/gim, '<h3>$1</h3>')
      // Bullet points
      .replace(/^\- (.*$)/gim, '<ul><li>$1</li></ul>')
      // Merge adjacent ULs (simple fix)
      .replace(/<\/ul>\s*<ul>/g, '')
      // Newlines to <br>
      .replace(/\n/g, '<br>');
    return html;
  }

  // --- Initialize ---
  initBtn.addEventListener('click', async () => {
    initBtn.disabled = true;
    initBtn.textContent = "Loading Transcript...";
    statusBadge.textContent = "Loading...";

    chrome.tabs.query({ active: true, currentWindow: true }, async (tabs) => {
      const activeTab = tabs[0];
      if (!activeTab || !activeTab.url) {
        setStatus("Error: No Tab", "error");
        return;
      }

      try {
        const response = await fetch(`${API_BASE}/init`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ video_url: activeTab.url })
        });

        if (!response.ok) throw new Error('Init failed');

        // Success
        setStatus("Connected", "active");
        initScreen.classList.add('hidden');
        chatView.style.display = 'flex';

      } catch (error) {
        setStatus("Connection Failed", "error");
        initBtn.textContent = "Retry Connection";
        initBtn.disabled = false;
        alert("Ensure python server is running!");
      }
    });
  });

  function setStatus(text, type) {
    statusBadge.textContent = text;
    statusBadge.className = 'status-badge ' + type;
  }

  // --- Chat ---
  async function sendMessage() {
    const text = userInput.value.trim();
    if (!text) return;

    appendMessage(text, 'user-msg');
    userInput.value = '';

    // Loading indicator placeholder
    const loadingId = 'loading-' + Date.now();
    appendMessage('Thinking...', 'ai-msg', loadingId);

    try {
      const response = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: text })
      });

      if (!response.ok) throw new Error('Chat failed');

      const data = await response.json();

      // Replace loading message with actual content
      const loadingDiv = document.getElementById(loadingId);
      if (loadingDiv) {
        loadingDiv.innerHTML = parseMarkdown(data.answer);
      } else {
        appendMessage(data.answer, 'ai-msg', null, true);
      }

    } catch (error) {
      const loadingDiv = document.getElementById(loadingId);
      if (loadingDiv) loadingDiv.innerText = "Error: " + error.message;
    }
  }

  sendBtn.addEventListener('click', sendMessage);
  userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') sendMessage();
  });

  function appendMessage(text, className, id = null, isHtml = false) {
    const div = document.createElement('div');
    div.classList.add('message', className);
    if (id) div.id = id;

    if (isHtml) {
      div.innerHTML = parseMarkdown(text);
    } else {
      div.innerText = text;
    }

    messagesDiv.appendChild(div);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
  }
});
