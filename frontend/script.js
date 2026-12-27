
/* =========================================
   AGENTOS v0.5.0
   Frontend & API Integration
   Developed by Sahil Muneer Nowsheri
========================================= */

"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const API_BASE = "http://127.0.0.1:8000";

    // DOM Elements

    const chatForm = document.getElementById("chat-form");
    const messageInput = document.getElementById("message-input");
    const sendBtn = document.getElementById("send-btn");
    const chatContainer = document.getElementById("chat-container");
    const welcomeScreen = document.getElementById("welcome-screen");
    const typingIndicator = document.getElementById("typing-indicator");
    const newChatBtn = document.getElementById("new-chat-btn");

    const statusDot = document.getElementById("status-dot");
    const connectionText = document.getElementById("connection-text");

    let isProcessing = false;

    // Update Element

    function updateText(id, value) {
        const element = document.getElementById(id);

        if (element) {
            element.textContent = value;
        }
    }

    // Scroll Chat

    function scrollToBottom() {
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    // API Request

    async function apiRequest(endpoint, options = {}) {

        const response = await fetch(
            `${API_BASE}${endpoint}`,
            options
        );

        if (!response.ok) {
            throw new Error(`HTTP Error: ${response.status}`);
        }

        return await response.json();
    }

    // Backend Connection Status

    function updateConnection(online) {

        statusDot.classList.remove("online", "offline");

        statusDot.classList.add(
            online ? "online" : "offline"
        );

        connectionText.textContent = online
            ? "Backend Online"
            : "Backend Offline";
    }

    async function checkConnection() {

        try {

            const data = await apiRequest("/api/health");

            updateConnection(data.status === "healthy");

        } catch (error) {

            updateConnection(false);
        }
    }

    // Live System Statistics

    async function loadStatistics() {

        try {

            const data = await apiRequest("/api/status");

            const stats = data.statistics || {};

            updateText(
                "agent-count",
                data.available_agents ?? 0
            );

            updateText(
                "tool-count",
                data.available_tools ?? 0
            );

            updateText(
                "task-count",
                stats.session_tasks ?? 0
            );

            updateText(
                "success-rate",
                `${Number(stats.success_rate ?? 0).toFixed(2)}%`
            );

            updateText(
                "saved-messages",
                data.saved_messages ?? 0
            );

            updateText("model-name", data.model ?? "Unknown");

            updateConnection(true);

        } catch (error) {

            updateConnection(false);

            console.error(
                "Statistics Error:",
                error
            );
        }
    }

    // Create Metadata Badge

    function createMeta(text) {

        const span = document.createElement("span");

        span.textContent = text;

        return span;
    }

    // Create Chat Message

    function addMessage(role, text, data = {}) {

        if (welcomeScreen) {
            welcomeScreen.hidden = true;
        }

        const message = document.createElement("div");

        message.className = `message ${role}`;

        if (data.success === false) {
            message.classList.add("error");
        }

        const avatar = document.createElement("div");

        avatar.className = "message-avatar";

        avatar.textContent = role === "user"
            ? "S"
            : "A";

        const content = document.createElement("div");

        content.className = "message-content";

        const header = document.createElement("div");

        header.className = "message-header";

        if (role === "user") {

            header.textContent = "You";

        } else if (data.execution_mode === "tool") {

            header.textContent =
                `AgentOS • ${data.tool || "Local Tool"}`;

        } else {

            header.textContent =
                `AgentOS • ${data.agent || "AI Assistant"}`;
        }

        const messageText = document.createElement("div");

        messageText.className = "message-text";

        messageText.textContent = text;

        content.appendChild(header);
        content.appendChild(messageText);

        // Assistant Response Metadata

        if (role === "assistant") {

            const meta = document.createElement("div");

            meta.className = "message-meta";

            if (data.execution_mode) {

                meta.appendChild(
                    createMeta(
                        data.execution_mode === "tool"
                            ? "Local Tool"
                            : "AI Agent"
                    )
                );
            }

            if (data.category) {

                meta.appendChild(
                    createMeta(`Category: ${data.category}`)
                );
            }

            if (data.model) {

                meta.appendChild(
                    createMeta(`Model: ${data.model}`)
                );
            }

            if (data.response_time !== undefined) {

                meta.appendChild(
                    createMeta(
                        `AI Time: ${Number(data.response_time).toFixed(2)}s`
                    )
                );
            }

            if (data.total_execution_time !== undefined) {

                meta.appendChild(
                    createMeta(
                        `Total Time: ${Number(data.total_execution_time).toFixed(4)}s`
                    )
                );
            }

            if (data.success !== undefined) {

                meta.appendChild(
                    createMeta(
                        data.success
                            ? "SUCCESS"
                            : "FAILED"
                    )
                );
            }

            if (meta.children.length > 0) {
                content.appendChild(meta);
            }
        }

        message.appendChild(avatar);
        message.appendChild(content);

        chatContainer.appendChild(message);

        scrollToBottom();
    }

    // Processing Indicator

    function setProcessing(processing) {

        isProcessing = processing;

        sendBtn.disabled = processing;
        messageInput.disabled = processing;

        if (newChatBtn) {
            newChatBtn.disabled = processing;
        }

        if (typingIndicator) {
            typingIndicator.hidden = !processing;
        }

        sendBtn.textContent = processing
            ? "Processing..."
            : "Send";

        if (processing) {
            scrollToBottom();
        }
    }

    // Send Message to AgentOS API

    async function sendMessage(message) {

        const text = message.trim();

        if (!text || isProcessing) {
            return;
        }

        if (text.length > 10000) {
            alert("Message must not exceed 10000 characters.");
            return;
        }

        addMessage("user", text);

        messageInput.value = "";
        messageInput.style.height = "auto";

        setProcessing(true);

        try {

            const data = await apiRequest("/api/chat", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    message: text
                })
            });

            if (data.success) {

                addMessage(
                    "assistant",
                    data.response || "No response received.",
                    data
                );

            } else {

                addMessage(
                    "assistant",
                    data.error || "Task execution failed.",
                    data
                );
            }

            updateConnection(true);

        } catch (error) {

            addMessage(
                "assistant",
                "Unable to connect to AgentOS. Please check whether the FastAPI server is running.",
                {
                    success: false
                }
            );

            console.error("Chat Error:", error);

            await checkConnection();

        } finally {

            setProcessing(false);

            messageInput.focus();

            await loadStatistics();
        }
    }

    // Chat Form Submit

    chatForm.addEventListener("submit", (event) => {

        event.preventDefault();

        sendMessage(messageInput.value);
    });

    // Enter to Send
    // Shift + Enter for New Line

    messageInput.addEventListener("keydown", (event) => {

        if (
            event.key === "Enter" &&
            !event.shiftKey &&
            !event.isComposing
        ) {

            event.preventDefault();

            sendMessage(messageInput.value);
        }
    });

    // Auto Resize Input

    messageInput.addEventListener("input", () => {

        messageInput.style.height = "auto";

        messageInput.style.height =
            `${Math.min(messageInput.scrollHeight, 150)}px`;
    });

    // Suggestion Cards

    document.querySelectorAll(".suggestion-card")
        .forEach((card) => {

            card.addEventListener("click", () => {

                const prompt = card.dataset.prompt;

                if (prompt && !isProcessing) {

                    sendMessage(prompt);
                }
            });
        });

    // New Chat

    if (newChatBtn) {

        newChatBtn.addEventListener("click", () => {

            if (isProcessing) {
                return;
            }

            chatContainer
                .querySelectorAll(".message")
                .forEach((message) => message.remove());

            if (welcomeScreen) {
                welcomeScreen.hidden = false;
            }

            messageInput.value = "";
            messageInput.style.height = "auto";

            messageInput.focus();
        });
    }

    // Initial Application Setup

    async function initialize() {

        console.log("AgentOS v0.5.0 initialized");

        setProcessing(false);

        await checkConnection();

        await loadStatistics();

        messageInput.focus();
    }

    // Refresh System Status Every 5 Seconds

    setInterval(loadStatistics, 5000);

    initialize();

});
