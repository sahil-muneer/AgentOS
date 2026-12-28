/* =========================================
   AGENTOS v0.6.0
   Persistent Conversation Management
   Developed by Sahil Muneer Nowsheri
========================================= */

"use strict";

document.addEventListener("DOMContentLoaded", () => {

    // APPLICATION CONFIGURATION

    const API_BASE = window.location.origin;

    const STORAGE_KEY = "agentos_active_conversation";

    // DOM ELEMENTS

    const get = (id) => document.getElementById(id);

    const chatForm = get("chat-form");
    const messageInput = get("message-input");
    const sendBtn = get("send-btn");
    const chatContainer = get("chat-container");
    const welcomeScreen = get("welcome-screen");
    const typingIndicator = get("typing-indicator");
    const newChatBtn = get("new-chat-btn");

    const conversationList = get("conversation-list");
    const conversationTitle = get("conversation-title");
    const searchInput = get("search-conversations");

    const statusDot = get("status-dot");
    const connectionText = get("connection-text");

    const sidebar = get("sidebar");
    const overlay = get("sidebar-overlay");
    const notification = get("notification");


    // APPLICATION STATE

    let conversations = [];

    let activeConversationId = null;

    let isProcessing = false;

    let notificationTimer = null;

    let statisticsLoading = false;


    // ==========================================
    // UTILITY FUNCTIONS
    // ==========================================

    function updateText(id, value) {

        const element = get(id);

        if (element) {
            element.textContent = value;
        }

    }


    function scrollToBottom() {

        chatContainer.scrollTop =
            chatContainer.scrollHeight;

    }


    function showNotification(
        message,
        isError = false
    ) {

        clearTimeout(notificationTimer);

        notification.textContent = message;

        notification.className = isError
            ? "notification error"
            : "notification";

        notification.hidden = false;

        notificationTimer = setTimeout(() => {

            notification.hidden = true;

        }, isError ? 7000 : 3000);

    }


    function saveActiveConversation(id) {

        try {

            if (id) {

                localStorage.setItem(
                    STORAGE_KEY,
                    id
                );

            } else {

                localStorage.removeItem(
                    STORAGE_KEY
                );

            }

        } catch (error) {

            console.warn(
                "Unable to save selected chat.",
                error
            );

        }

    }


    function getSavedConversation() {

        try {

            return localStorage.getItem(
                STORAGE_KEY
            );

        } catch (error) {

            return null;

        }

    }


    // ==========================================
    // API REQUEST ENGINE
    // ==========================================

    async function apiRequest(
        endpoint,
        options = {}
    ) {

        const response = await fetch(

            `${API_BASE}${endpoint}`,

            options

        );

        const data = await response.json();

        if (!response.ok) {

            const detail =
                typeof data.detail === "string"
                    ? data.detail
                    : `HTTP error ${response.status}`;

            const error = new Error(detail);

            error.status = response.status;

            throw error;

        }

        return data;

    }


    function jsonOptions(method, body) {

        return {

            method,

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(body)

        };

    }


    // ==========================================
    // BACKEND CONNECTION
    // ==========================================

    function updateConnection(online) {

        statusDot.className = online
            ? "status-dot online"
            : "status-dot offline";

        connectionText.textContent = online
            ? "Backend Online"
            : "Backend Offline";

    }


    async function loadStatistics() {

        if (statisticsLoading) {
            return;
        }

        statisticsLoading = true;

        try {

            const data = await apiRequest(
                "/api/status"
            );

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

                `${Number(
                    stats.success_rate ?? 0
                ).toFixed(2)}%`

            );

            updateText(
                "saved-messages",
                data.database_messages ?? 0
            );

            updateText(
                "model-name",
                data.model ?? "Unknown"
            );

            updateConnection(true);

        } catch (error) {

            updateConnection(false);

            console.error(
                "Statistics error:",
                error
            );

        } finally {

            statisticsLoading = false;

        }

    }


    // ==========================================
    // MOBILE SIDEBAR
    // ==========================================

    function openSidebar() {

        sidebar.classList.add("open");

        overlay.hidden = false;

        get("open-sidebar").setAttribute(
            "aria-expanded",
            "true"
        );

    }


    function closeSidebar() {

        sidebar.classList.remove("open");

        overlay.hidden = true;

        get("open-sidebar").setAttribute(
            "aria-expanded",
            "false"
        );

    }


    get("open-sidebar").addEventListener(
        "click",
        openSidebar
    );

    get("close-sidebar").addEventListener(
        "click",
        closeSidebar
    );

    overlay.addEventListener(
        "click",
        closeSidebar
    );

    document.addEventListener("keydown", (event) => {

        if (event.key === "Escape") {
            closeSidebar();
        }

    });

    window.addEventListener("resize", () => {

        if (window.innerWidth > 768) {
            closeSidebar();
        }

    });


    // ==========================================
    // PROCESSING STATE
    // ==========================================

    function setProcessing(
        processing,
        generating = false
    ) {

        isProcessing = processing;

        sendBtn.disabled = processing;

        messageInput.disabled = processing;

        newChatBtn.disabled = processing;

        typingIndicator.hidden = !(
            processing && generating
        );

        sendBtn.textContent =
            processing && generating
                ? "Processing..."
                : "Send ➤";

        document.querySelectorAll(
            ".conversation-item button, .suggestion-card"
        ).forEach((button) => {

            button.disabled = processing;

        });

    }


    // ==========================================
    // CLEAR VISIBLE MESSAGES
    // ==========================================

    function clearChatDisplay() {

        chatContainer.querySelectorAll(
            ".message"
        ).forEach((message) => {

            message.remove();

        });

        welcomeScreen.hidden = false;

        messageInput.value = "";

        messageInput.style.height = "auto";

        chatContainer.scrollTop = 0;

    }


    // ==========================================
    // MARKDOWN RENDERING
    // ==========================================

    function renderMarkdown(text, target) {

        const source = String(text ?? "");

        if (!window.marked || !window.DOMPurify) {

            target.textContent = source;

            return;

        }

        try {

            const html = window.marked.parse(
                source,
                {
                    gfm: true,
                    breaks: true
                }
            );

            const clean = window.DOMPurify.sanitize(
                html,
                {

                    ALLOWED_TAGS: [

                        "p", "br", "strong", "em",
                        "del", "h1", "h2", "h3",
                        "h4", "h5", "h6", "ul",
                        "ol", "li", "blockquote",
                        "pre", "code", "table",
                        "thead", "tbody", "tr",
                        "th", "td", "hr"

                    ],

                    ALLOWED_ATTR: [
                        "class",
                        "start"
                    ],

                    ALLOW_DATA_ATTR: false,

                    RETURN_DOM_FRAGMENT: true

                }
            );

            // Keep only programming language classes.

            clean.querySelectorAll("[class]")
                .forEach((element) => {

                    const language =
                        [...element.classList].find(
                            (name) =>
                                /^language-[a-z0-9_+#.-]+$/i
                                    .test(name)
                        );

                    element.removeAttribute("class");

                    if (
                        element.tagName === "CODE" &&
                        language
                    ) {

                        element.classList.add(language);

                    }

                });

            target.replaceChildren(clean);

            target.classList.add("markdown-content");


            // Code block formatting

            target.querySelectorAll("pre > code")
                .forEach((code) => {

                    const original = code.textContent;

                    const languageClass =
                        [...code.classList].find(
                            (name) =>
                                name.startsWith("language-")
                        );

                    const language = languageClass
                        ? languageClass.slice(9)
                        : "text";

                    const pre = code.parentElement;

                    const wrapper =
                        document.createElement("div");

                    wrapper.className = "code-block";

                    const toolbar =
                        document.createElement("div");

                    toolbar.className = "code-toolbar";

                    const label =
                        document.createElement("span");

                    label.textContent = language;

                    const copy =
                        document.createElement("button");

                    copy.type = "button";

                    copy.className = "copy-code-btn";

                    copy.textContent = "Copy code";

                    copy.addEventListener(
                        "click",
                        async () => {

                            try {

                                await navigator.clipboard
                                    .writeText(original);

                                copy.textContent = "Copied!";

                            } catch (error) {

                                copy.textContent =
                                    "Copy manually";

                            }

                            setTimeout(() => {

                                copy.textContent =
                                    "Copy code";

                            }, 1800);

                        }
                    );

                    if (window.hljs) {

                        try {

                            window.hljs.highlightElement(
                                code
                            );

                        } catch (error) {

                            code.textContent = original;

                        }

                    }

                    toolbar.append(label, copy);

                    pre.replaceWith(wrapper);

                    wrapper.append(toolbar, pre);

                });


            // Markdown table formatting

            target.querySelectorAll("table")
                .forEach((table) => {

                    const wrapper =
                        document.createElement("div");

                    wrapper.className = "markdown-table";

                    table.replaceWith(wrapper);

                    wrapper.appendChild(table);

                });

        } catch (error) {

            target.classList.remove("markdown-content");

            target.textContent = source;

            console.warn(
                "Markdown rendering failed:",
                error
            );

        }

    }


    // ==========================================
    // MESSAGE METADATA
    // ==========================================

    function createMeta(text) {

        const span = document.createElement("span");

        span.textContent = text;

        return span;

    }


    // ==========================================
    // DISPLAY CHAT MESSAGE
    // ==========================================

    function addMessage(
        role,
        text,
        data = {},
        autoScroll = true
    ) {

        welcomeScreen.hidden = true;

        const message = document.createElement("div");

        message.className = role === "user"
            ? "message user"
            : "message assistant";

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

        if (

            role === "assistant" &&

            data.success === true &&

            data.execution_mode !== "tool"

        ) {

            renderMarkdown(text, messageText);

        } else {

            messageText.textContent = text;

        }

        content.append(header, messageText);


        // Response metadata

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
                    createMeta(
                        `Category: ${data.category}`
                    )
                );

            }

            if (data.model) {

                meta.appendChild(
                    createMeta(
                        `Model: ${data.model}`
                    )
                );

            }

            if (data.response_time != null) {

                meta.appendChild(

                    createMeta(

                        `AI Time: ${Number(
                            data.response_time
                        ).toFixed(2)}s`

                    )

                );

            }

            if (data.total_execution_time != null) {

                meta.appendChild(

                    createMeta(

                        `Total Time: ${Number(
                            data.total_execution_time
                        ).toFixed(4)}s`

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

            if (
                data.success &&
                data.memory_saved === false
            ) {

                meta.appendChild(
                    createMeta("Not saved")
                );

            }

            if (meta.children.length > 0) {

                content.appendChild(meta);

            }

        }

        message.append(avatar, content);

        chatContainer.appendChild(message);

        if (autoScroll) {

            scrollToBottom();

        }

    }


    // ==========================================
    // RENDER CONVERSATION SIDEBAR
    // ==========================================

    function renderConversationList() {

        conversationList.replaceChildren();

        const search = searchInput.value
            .trim()
            .toLowerCase();

        const filtered = conversations.filter(
            (conversation) =>

                conversation.title
                    .toLowerCase()
                    .includes(search)

        );

        updateText(
            "conversation-count",
            conversations.length
        );

        if (filtered.length === 0) {

            const empty = document.createElement("p");

            empty.className = "empty-history";

            empty.textContent = search
                ? "No matching conversations."
                : "No conversations yet.";

            conversationList.appendChild(empty);

            return;

        }

        filtered.forEach((conversation) => {

            const item = document.createElement("div");

            item.className = "conversation-item";

            if (
                conversation.id === activeConversationId
            ) {

                item.classList.add("active");

            }


            // Open conversation button

            const open = document.createElement("button");

            open.className = "conversation-open";

            open.type = "button";

            open.disabled = isProcessing;

            open.title = conversation.title;

            const name = document.createElement("span");

            name.className = "conversation-name";

            name.textContent = conversation.title;

            const details =
                document.createElement("span");

            details.className = "conversation-details";

            const count = conversation.message_count;

            details.textContent =
                `${count} ${count === 1 ? "message" : "messages"}`;

            open.append(name, details);

            open.addEventListener("click", () => {

                openConversation(conversation.id);

            });


            // Conversation actions

            const actions =
                document.createElement("div");

            actions.className = "conversation-actions";


            // Rename button

            const rename =
                document.createElement("button");

            rename.className = "icon-btn";

            rename.type = "button";

            rename.textContent = "✎";

            rename.title = "Rename conversation";

            rename.disabled = isProcessing;

            rename.setAttribute(
                "aria-label",
                `Rename ${conversation.title}`
            );

            rename.addEventListener("click", () => {

                renameConversation(conversation);

            });


            // Delete button

            const remove =
                document.createElement("button");

            remove.className = "icon-btn delete-btn";

            remove.type = "button";

            remove.textContent = "🗑";

            remove.title = "Delete conversation";

            remove.disabled = isProcessing;

            remove.setAttribute(
                "aria-label",
                `Delete ${conversation.title}`
            );

            remove.addEventListener("click", () => {

                deleteConversation(conversation);

            });

            actions.append(rename, remove);

            item.append(open, actions);

            conversationList.appendChild(item);

        });

    }


    // ==========================================
    // LOAD CONVERSATIONS FROM SQLITE API
    // ==========================================

    async function loadConversations() {

        const data = await apiRequest(
            "/api/conversations"
        );

        conversations = data.conversations || [];

        renderConversationList();

        const current = conversations.find(
            (item) => item.id === activeConversationId
        );

        if (current) {

            conversationTitle.textContent =
                current.title;

        }

        return conversations;

    }


    // ==========================================
    // CREATE CONVERSATION
    // ==========================================

    async function createConversation() {

        const data = await apiRequest(

            "/api/conversations",

            jsonOptions(
                "POST",
                {
                    title: "New Chat"
                }
            )

        );

        const conversation = data.conversation;

        if (!conversation || !conversation.id) {

            throw new Error(
                "Conversation creation failed."
            );

        }

        activeConversationId = conversation.id;

        saveActiveConversation(
            activeConversationId
        );

        conversationTitle.textContent =
            conversation.title;

        conversations.unshift(conversation);

        searchInput.value = "";

        renderConversationList();

        return conversation.id;

    }


    // ==========================================
    // NEW CHAT
    // ==========================================

    function startNewChat() {

        if (isProcessing) {
            return;
        }

        activeConversationId = null;

        saveActiveConversation(null);

        clearChatDisplay();

        conversationTitle.textContent =
            "New Chat";

        searchInput.value = "";

        renderConversationList();

        closeSidebar();

        messageInput.focus();

        // The database conversation is created
        // when the first message is sent.

    }


    // ==========================================
    // RESTORE CONVERSATION
    // ==========================================

    async function restoreConversation(id) {

        const data = await apiRequest(

            `/api/conversations/${encodeURIComponent(id)}`

        );

        const conversation = data.conversation;

        if (!conversation || !conversation.id) {

            throw new Error(
                "Invalid conversation response."
            );

        }

        clearChatDisplay();

        activeConversationId = conversation.id;

        saveActiveConversation(
            activeConversationId
        );

        conversationTitle.textContent =
            conversation.title;

        const messages = conversation.messages || [];

        messages.forEach((message) => {

            addMessage(

                message.role,

                message.content,

                message.metadata || {},

                false

            );

        });

        renderConversationList();

        scrollToBottom();

        closeSidebar();

    }


    async function openConversation(id) {

        if (isProcessing) {
            return;
        }

        if (id === activeConversationId) {

            closeSidebar();

            return;

        }

        setProcessing(true);

        try {

            await restoreConversation(id);

        } catch (error) {

            showNotification(
                error.message,
                true
            );

            if (error.status === 404) {

                try {

                    await loadConversations();

                } catch (refreshError) {

                    console.error(refreshError);

                }

            }

        } finally {

            setProcessing(false);

            messageInput.focus();

        }

    }


    // ==========================================
    // RENAME CONVERSATION
    // ==========================================

    async function renameConversation(conversation) {

        if (isProcessing) {
            return;
        }

        const newTitle = window.prompt(

            "Enter a new conversation title:",

            conversation.title

        );

        if (newTitle === null) {
            return;
        }

        const title = newTitle.trim();

        if (!title || title.length > 100) {

            showNotification(

                "Title must contain 1 to 100 characters.",

                true

            );

            return;

        }

        if (title === conversation.title) {
            return;
        }

        setProcessing(true);

        try {

            await apiRequest(

                `/api/conversations/${conversation.id}`,

                jsonOptions(
                    "PATCH",
                    { title }
                )

            );

            conversation.title = title;

            if (
                activeConversationId === conversation.id
            ) {

                conversationTitle.textContent = title;

            }

            renderConversationList();

            showNotification(
                "Conversation renamed successfully."
            );

            try {

                await loadConversations();

            } catch (error) {

                showNotification(
                    "Renamed. Refresh to update the list.",
                    true
                );

            }

        } catch (error) {

            showNotification(
                error.message,
                true
            );

        } finally {

            setProcessing(false);

        }

    }


    // ==========================================
    // DELETE CONVERSATION
    // ==========================================

    async function deleteConversation(conversation) {

        if (isProcessing) {
            return;
        }

        const confirmed = window.confirm(

            `Delete "${conversation.title}"?\n\n` +

            `This conversation contains ` +

            `${conversation.message_count} messages.\n\n` +

            "This action cannot be undone."

        );

        if (!confirmed) {
            return;
        }

        setProcessing(true);

        try {

            await apiRequest(

                `/api/conversations/${conversation.id}`,

                {
                    method: "DELETE"
                }

            );

            conversations = conversations.filter(

                (item) => item.id !== conversation.id

            );

            if (
                activeConversationId === conversation.id
            ) {

                activeConversationId = null;

                saveActiveConversation(null);

                clearChatDisplay();

                conversationTitle.textContent =
                    "New Chat";

            }

            renderConversationList();

            showNotification(
                "Conversation deleted successfully."
            );

            await loadStatistics();

        } catch (error) {

            showNotification(
                error.message,
                true
            );

            if (error.status === 404) {

                try {

                    await loadConversations();

                } catch (refreshError) {

                    console.error(refreshError);

                }

            }

        } finally {

            setProcessing(false);

        }

    }


    // ==========================================
    // SEND MESSAGE
    // ==========================================

    async function sendMessage(message) {

        const text = message.trim();

        if (!text || isProcessing) {
            return;
        }

        if (text.length > 10000) {

            showNotification(

                "Message exceeds 10000 characters.",

                true

            );

            return;

        }

        setProcessing(true, true);

        let displayed = false;

        try {

            // Create a database conversation
            // before sending the first message.

            if (!activeConversationId) {

                await createConversation();

            }

            const conversationId =
                activeConversationId;

            addMessage("user", text);

            displayed = true;

            messageInput.value = "";

            messageInput.style.height = "auto";

            const data = await apiRequest(

                "/api/chat",

                jsonOptions(

                    "POST",

                    {

                        message: text,

                        conversation_id: conversationId

                    }

                )

            );

            if (data.success) {

                addMessage(

                    "assistant",

                    data.response ||
                        "No response received.",

                    data

                );

                if (data.memory_warning) {

                    showNotification(

                        data.memory_warning,

                        true

                    );

                }

            } else {

                addMessage(

                    "assistant",

                    data.error ||
                        "Task execution failed.",

                    {

                        ...data,

                        success: false

                    }

                );

            }

            updateConnection(true);

            // Refresh automatic titles and counts.

            try {

                await loadConversations();

            } catch (error) {

                showNotification(

                    "Unable to refresh chat history.",

                    true

                );

            }

        } catch (error) {

            if (displayed) {

                addMessage(

                    "assistant",

                    error.message ||
                        "Unable to contact AgentOS.",

                    {
                        success: false
                    }

                );

            } else {

                showNotification(

                    "Unable to create conversation. " +
                    "Check the backend connection.",

                    true

                );

            }

            if (error.status === 404) {

                activeConversationId = null;

                saveActiveConversation(null);

                conversationTitle.textContent =
                    "Conversation unavailable";

                showNotification(

                    "This chat no longer exists. " +
                    "Click New Chat to continue.",

                    true

                );

                try {

                    await loadConversations();

                } catch (refreshError) {

                    console.error(refreshError);

                }

            }

            console.error(
                "Chat error:",
                error
            );

        } finally {

            setProcessing(false);

            messageInput.focus();

            await loadStatistics();

        }

    }


    // ==========================================
    // EVENT LISTENERS
    // ==========================================

    chatForm.addEventListener("submit", (event) => {

        event.preventDefault();

        sendMessage(messageInput.value);

    });


    messageInput.addEventListener(
        "keydown",
        (event) => {

            if (

                event.key === "Enter" &&

                !event.shiftKey &&

                !event.isComposing

            ) {

                event.preventDefault();

                sendMessage(messageInput.value);

            }

        }
    );


    messageInput.addEventListener("input", () => {

        messageInput.style.height = "auto";

        messageInput.style.height =

            `${Math.min(
                messageInput.scrollHeight,
                150
            )}px`;

    });


    newChatBtn.addEventListener(
        "click",
        startNewChat
    );


    searchInput.addEventListener(
        "input",
        renderConversationList
    );


    document.querySelectorAll(".suggestion-card")
        .forEach((card) => {

            card.addEventListener("click", () => {

                const prompt = card.dataset.prompt;

                if (prompt && !isProcessing) {

                    sendMessage(prompt);

                }

            });

        });


    // ==========================================
    // APPLICATION INITIALIZATION
    // ==========================================

    async function initialize() {

        console.log(
            "AgentOS v0.6.0 initialized"
        );

        setProcessing(true);

        try {

            await loadStatistics();

            await loadConversations();

            const savedId =
                getSavedConversation();

            const savedConversation =
                conversations.find(

                    (item) => item.id === savedId

                );

            if (savedConversation) {

                await restoreConversation(
                    savedConversation.id
                );

            } else {

                saveActiveConversation(null);

                clearChatDisplay();

                conversationTitle.textContent =
                    "AgentOS Workspace";

            }

        } catch (error) {

            console.error(
                "Initialization failed:",
                error
            );

            showNotification(

                "Unable to load conversations. " +
                "Check the server and refresh.",

                true

            );

        } finally {

            setProcessing(false);

            messageInput.focus();

        }

    }


    // Refresh backend statistics every 5 seconds

    setInterval(loadStatistics, 5000);
    initialize();

});