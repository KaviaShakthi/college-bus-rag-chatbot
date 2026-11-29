(() => {
  "use strict";

  const API_URL = "http://127.0.0.1:8000/chat";
  const TIMEOUT_MS = 60000;
  const WELCOME =
    "Hello! Welcome to CampusRide AI. I can help you find your college bus, routes, stops, timings and driver information. Where would you like to go today?";

  const SUGGESTIONS = [
    "Which buses stop at Thoraipakkam?",
    "Show buses going to Tambaram.",
    "What is the morning pickup time for BUS 15?",
    "Which buses are under maintenance?",
  ];

  const getElement = (id) => document.getElementById(id);

  const elements = {
    sidebar: getElement("sidebar"),
    overlay: getElement("overlay"),
    menuToggle: getElement("menuToggle"),
    newChat: getElement("newChatBtn"),
    navChat: getElement("navChat"),
    navRoutes: getElement("navRoutes"),
    chatView: getElement("chatView"),
    routesView: getElement("routesView"),
    scroll: getElement("chatScroll"),
    messages: getElement("messages"),
    suggestions: getElement("suggestions"),
    form: getElement("chatForm"),
    input: getElement("chatInput"),
    send: getElement("sendBtn"),
    statusDot: getElement("statusDot"),
    statusText: getElement("statusText"),
    onlineBadge: getElement("onlineBadge"),
    onlineText: getElement("onlineText"),
  };

  let busy = false;

  function createElement(tagName, className, text) {
    const element = document.createElement(tagName);

    if (className) {
      element.className = className;
    }

    if (text !== undefined) {
      element.textContent = text;
    }

    return element;
  }

  function createIcon(name) {
    const icon = document.createElement("i");
    icon.setAttribute("data-lucide", name);
    return icon;
  }

  function refreshIcons() {
    if (window.lucide?.createIcons) {
      window.lucide.createIcons();
    }
  }

  function scrollToLatestMessage() {
    elements.scroll.scrollTop = elements.scroll.scrollHeight;
  }

  function getStatusClass(status) {
    const normalizedStatus = status.toLowerCase();

    if (normalizedStatus.includes("maintenance")) return "maintenance";
    if (normalizedStatus.includes("review")) return "review";
    if (normalizedStatus.includes("inactive")) return "inactive";
    if (normalizedStatus.includes("active")) return "active";
    return "";
  }

  function setOnlineStatus(online) {
    const label = online ? "Online" : "Offline";

    elements.onlineText.textContent = label;
    elements.statusText.textContent = online
      ? "Assistant online"
      : "Backend unreachable";
    elements.statusDot.classList.toggle("off", !online);
    elements.onlineBadge.querySelector(".dot").classList.toggle("off", !online);
  }

  function cleanResponseText(text) {
    return text.replace(/\*\*|__|`/g, "").trim();
  }

  function renderAnswer(container, rawAnswer) {
    const lines = String(rawAnswer)
      .replace(/\r/g, "")
      .split("\n")
      .map((line) => line.trimEnd())
      .filter((line) => line.trim());

    let card = null;
    let cardRows = null;
    let plainList = null;
    let hasCards = false;

    lines.forEach((line) => {
      const text = line.trim();
      const numberedItem = text.match(/^(\d+)[.)]\s+(.*)$/);
      const bulletItem = text.match(/^[-*•]\s+(.*)$/);

      if (numberedItem) {
        hasCards = true;
        plainList = null;
        card = createElement("div", "bus-card");

        const title = createElement("h4");
        title.append(
          createElement("span", "idx", numberedItem[1]),
          document.createTextNode(cleanResponseText(numberedItem[2]))
        );

        cardRows = createElement("ul", "bus-rows");
        card.append(title, cardRows);
        container.appendChild(card);
      } else if (bulletItem) {
        const body = cleanResponseText(bulletItem[1]);
        const keyValue = body.match(/^([^:]{1,40}):\s*(.*)$/);
        const listItem = createElement("li");

        if (keyValue) {
          listItem.append(createElement("span", "k", `${keyValue[1]}:`));

          const value = createElement("span", "v");

          if (/^status$/i.test(keyValue[1].trim())) {
            const statusClass = getStatusClass(keyValue[2]);
            const badge = createElement(
              "span",
              `badge ${statusClass}`,
              keyValue[2]
            );

            value.appendChild(badge);

            if (statusClass && card) {
              card.classList.add(`s-${statusClass}`);
            }
          } else {
            value.textContent = keyValue[2];
          }

          listItem.appendChild(value);
        } else {
          listItem.textContent = body;
        }

        if (cardRows) {
          cardRows.appendChild(listItem);
        } else {
          if (!plainList) {
            plainList = createElement("ul", "plain-list");
            container.appendChild(plainList);
          }

          plainList.appendChild(createElement("li", "", body));
        }
      } else {
        card = null;
        cardRows = null;
        plainList = null;

        container.appendChild(
          createElement("p", hasCards ? "" : "answer-intro", cleanResponseText(text))
        );
      }
    });

    if (!container.childNodes.length) {
      container.textContent = String(rawAnswer);
    }
  }

  function addMessage(role, content, isError = false) {
    const row = createElement(
      "div",
      `msg ${role}${isError ? " error" : ""}`
    );

    const avatar = createElement("div", "avatar");
    avatar.appendChild(createIcon(role === "ai" ? "bot" : "user"));

    const bubble = createElement("div", "bubble");

    if (role === "ai" && !isError) {
      renderAnswer(bubble, content);
    } else {
      bubble.textContent = content;
    }

    row.append(avatar, bubble);
    elements.messages.appendChild(row);
    refreshIcons();
    scrollToLatestMessage();

    return row;
  }

  function addTypingIndicator() {
    const row = createElement("div", "msg ai");
    const avatar = createElement("div", "avatar");
    avatar.appendChild(createIcon("bot"));

    const bubble = createElement("div", "bubble");
    const dots = createElement("span", "typing");
    dots.append(
      createElement("i"),
      createElement("i"),
      createElement("i")
    );
    dots.setAttribute("aria-label", "CampusRide AI is typing");

    bubble.appendChild(dots);
    row.append(avatar, bubble);
    elements.messages.appendChild(row);
    refreshIcons();
    scrollToLatestMessage();

    return row;
  }

  async function askBackend(question) {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), TIMEOUT_MS);

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question }),
        signal: controller.signal,
      });

      if (!response.ok) {
        throw new Error(`SERVER_${response.status}`);
      }

      const data = await response.json();

      if (!data || typeof data.answer !== "string") {
        throw new Error("BAD_RESPONSE");
      }

      return data.answer;
    } finally {
      clearTimeout(timeout);
    }
  }

  function getErrorMessage(error) {
    if (error.name === "AbortError") {
      return "The server took too long to respond. Please try again.";
    }

    if (error.message?.startsWith("SERVER_")) {
      const status = error.message.slice(7);
      return `The server returned an error (${status}). Check the backend logs and try again.`;
    }

    if (error.message === "BAD_RESPONSE") {
      return 'The server sent an unexpected response. Expected a JSON object with an "answer" field.';
    }

    return "Can't reach the backend at http://127.0.0.1:8000. Make sure the FastAPI server is running and CORS is enabled.";
  }

  function setBusy(state) {
    busy = state;
    elements.send.disabled = state;
    elements.send.classList.toggle("loading", state);
    elements.input.disabled = state;

    if (!state) {
      elements.input.focus();
    }
  }

  function showChat() {
    elements.chatView.classList.remove("hidden");
    elements.routesView.classList.add("hidden");
    elements.navChat.classList.add("active");
    elements.navRoutes.classList.remove("active");
  }

  function closeMenu() {
    elements.sidebar.classList.remove("open");
    elements.overlay.classList.remove("show");
  }

  function openMenu() {
    elements.sidebar.classList.add("open");
    elements.overlay.classList.add("show");
  }

  async function sendQuestion(text) {
    const question = text.trim();

    if (!question || busy) {
      return;
    }

    showChat();
    elements.suggestions.replaceChildren();
    addMessage("user", question);
    elements.input.value = "";
    resizeInput();
    setBusy(true);

    const typingIndicator = addTypingIndicator();

    try {
      const answer = await askBackend(question);
      typingIndicator.remove();
      addMessage("ai", answer);
      setOnlineStatus(true);
    } catch (error) {
      typingIndicator.remove();
      addMessage("ai", getErrorMessage(error), true);

      if (!error.message?.startsWith("SERVER_")) {
        setOnlineStatus(false);
      }
    } finally {
      setBusy(false);
    }
  }

  function renderSuggestions() {
    elements.suggestions.replaceChildren();

    SUGGESTIONS.forEach((question) => {
      const button = createElement("button", "chip", question);
      button.type = "button";
      button.addEventListener("click", () => sendQuestion(question));
      elements.suggestions.appendChild(button);
    });
  }

  function startNewConversation() {
    if (busy) return;

    elements.messages.replaceChildren();
    addMessage("ai", WELCOME);
    renderSuggestions();
    showChat();
    closeMenu();
  }

  function showRoutes() {
    elements.routesView.classList.remove("hidden");
    elements.chatView.classList.add("hidden");
    elements.navRoutes.classList.add("active");
    elements.navChat.classList.remove("active");
    closeMenu();
  }

  function resizeInput() {
    elements.input.style.height = "auto";
    elements.input.style.height =
      Math.min(elements.input.scrollHeight, 130) + "px";
  }

  elements.form.addEventListener("submit", (event) => {
    event.preventDefault();
    sendQuestion(elements.input.value);
  });

  elements.input.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      sendQuestion(elements.input.value);
    }
  });

  elements.input.addEventListener("input", resizeInput);
  elements.newChat.addEventListener("click", startNewConversation);
  elements.navChat.addEventListener("click", () => {
    showChat();
    closeMenu();
  });
  elements.navRoutes.addEventListener("click", showRoutes);
  elements.menuToggle.addEventListener("click", openMenu);
  elements.overlay.addEventListener("click", closeMenu);

  document.querySelectorAll(".route-card, .tile").forEach((button) => {
    button.addEventListener("click", () => {
      sendQuestion(button.dataset.q || "");
    });
  });

  startNewConversation();
  refreshIcons();
})();
