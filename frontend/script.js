/* =========================================
   AgentOS v0.8.0
   Document Intelligence & Real-Time Chat

   Developed by Sahil Muneer Nowsheri
   Mission AgentOS 2027
========================================= */

"use strict";

document.addEventListener("DOMContentLoaded", () => {

    // =========================================
    // CONFIGURATION
    // =========================================

    const API_BASE = window.location.origin;
    const STORAGE_KEY = "agentos_active_conversation";

    const get = (id) => document.getElementById(id);

    // =========================================
    // DOM ELEMENTS
    // =========================================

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

    // Document elements

    const attach = get("attach-btn");
    const picker = get("document-input");
    const panel = get("document-panel");
    const list = get("document-list");
    const mode = get("document-mode");
    const progress = get("upload-status");

    const normalHint = messageInput.placeholder;

    // =========================================
    // APPLICATION STATE
    // =========================================

    let conversations = [];
    let activeConversationId = null;

    let isProcessing = false;
    let activeStream = null;

    let notificationTimer = null;
    let statisticsLoading = false;

    // =========================================
    // GENERAL UTILITIES
    // =========================================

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

    function label(tag, css, value) {

        const element = document.createElement(tag);

        element.className = css;
        element.textContent = value;

        return element;
    }

    // =========================================
    // NOTIFICATIONS
    // =========================================

    function showNotification(message, isError = false) {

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

    // =========================================
    // LOCAL STORAGE
    // =========================================

    function saveActiveConversation(id) {

        try {

            if (id) {

                localStorage.setItem(STORAGE_KEY, id);

            } else {

                localStorage.removeItem(STORAGE_KEY);
            }

        } catch (error) {

            console.warn(
                "Unable to save selected conversation.",
                error
            );
        }
    }

    function getSavedConversation() {

        try {

            return localStorage.getItem(STORAGE_KEY);

        } catch {

            return null;
        }
    }

    // =========================================
    // API REQUEST HANDLER
    // =========================================

    async function apiRequest(endpoint, options = {}) {

        const response = await fetch(
            `${API_BASE}${endpoint}`,
            options
        );

        const data = await response.json().catch(() => null);

        if (!response.ok) {

            const detail =
                typeof data?.detail === "string"
                    ? data.detail
                    : `HTTP error ${response.status}`;

            const error = new Error(detail);

            error.status = response.status;

            throw error;
        }

        if (data === null) {

            throw new Error(
                "Invalid response received from server."
            );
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

    // =========================================
    // BACKEND CONNECTION
    // =========================================

    function updateConnection(online) {

        statusDot.className = online
            ? "status-dot online"
            : "status-dot offline";

        connectionText.textContent = online
            ? "Backend Online"
            : "Backend Offline";
    }

    // =========================================
    // SYSTEM STATISTICS
    // =========================================

    async function loadStatistics() {

        if (statisticsLoading) {
            return;
        }

        statisticsLoading = true;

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

    // =========================================
    // SIDEBAR MANAGEMENT
    // =========================================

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

    // =========================================
    // APPLICATION PROCESSING STATE
    // =========================================

    function setProcessing(
        processing,
        generating = false
    ) {

        isProcessing = processing;

        syncDocs();

        sendBtn.classList.remove("stopping");

        sendBtn.disabled = processing;

        messageInput.disabled = processing;

        newChatBtn.disabled = processing;

        typingIndicator.textContent =
            "Preparing your chat...";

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

    // =========================================
    // CLEAR CHAT DISPLAY
    // =========================================

    function clearChatDisplay() {

        chatContainer.querySelectorAll(".message")
            .forEach((message) => {

                message.remove();
            });

        welcomeScreen.hidden = false;

        messageInput.value = "";

        messageInput.style.height = "auto";

        chatContainer.scrollTop = 0;
    }

    // =========================================
    // DOCUMENT API URL
    // =========================================

    function docsURL(id) {

        return (
            "/api/conversations/" +
            encodeURIComponent(id) +
            "/documents"
        );
    }

    // =========================================
    // DOCUMENT CONTROL STATE
    // =========================================

    function syncDocs() {

        attach.disabled = isProcessing;

        mode.disabled = isProcessing || panel.hidden;

        list.querySelectorAll("button")
            .forEach((button) => {

                button.disabled = isProcessing;
            });

        messageInput.placeholder = mode.checked
            ? "Ask about your documents..."
            : normalHint;
    }

    mode.addEventListener("change", syncDocs);

    // =========================================
    // RENDER DOCUMENT LIST
    // =========================================

    function drawDocs(files = [], enabled = false) {

        list.replaceChildren();

        panel.hidden = files.length === 0;

        get("document-count").textContent =
            files.length;

        mode.checked = enabled && files.length > 0;

        for (const file of files) {

            const row = label(
                "div",
                "document-item",
                ""
            );

            const icon = label(
                "span",
                "document-icon",
                file.filename.toLowerCase().endsWith(".pdf")
                    ? "📄"
                    : "📝"
            );

            const info = label(
                "div",
                "document-info",
                ""
            );

            info.append(

                label(
                    "span",
                    "document-name",
                    file.filename
                ),

                label(
                    "span",
                    "document-meta",
                    `${file.chunk_count} chunks`
                )
            );

            const remove = label(
                "button",
                "document-delete-btn",
                "Delete"
            );

            remove.type = "button";

            remove.setAttribute(
                "aria-label",
                `Delete ${file.filename}`
            );

            remove.addEventListener("click", () => {

                if (isProcessing) {
                    return;
                }

                const confirmed = window.confirm(

                    "Delete " +
                    file.filename +
                    " from this chat?\n\n" +

                    "The indexed document will be removed. " +

                    "Previously saved answers and evidence " +

                    "will remain in chat history."
                );

                if (confirmed) {

                    changeDoc(
                        null,
                        file.document_id
                    );
                }
            });

            row.append(icon, info, remove);

            list.append(row);
        }

        syncDocs();
    }

    // =========================================
    // LOAD CONVERSATION DOCUMENTS
    // =========================================

    async function loadDocs(enabled = false) {

        const id = activeConversationId;

        drawDocs();

        if (!id) {
            return;
        }

        try {

            const data = await apiRequest(
                docsURL(id)
            );

            if (id === activeConversationId) {

                drawDocs(
                    data.documents || [],
                    enabled
                );
            }

        } catch (error) {

            showNotification(
                "Unable to load conversation documents.",
                true
            );

            console.error(
                "Document loading error:",
                error
            );
        }
    }

    // =========================================
    // ATTACHMENT BUTTON
    // =========================================

    attach.addEventListener("click", () => {

        if (!isProcessing) {
            picker.click();
        }
    });

    // =========================================
    // FILE SELECTION AND VALIDATION
    // =========================================

    picker.addEventListener("change", () => {

        const file = picker.files[0];

        picker.value = "";

        if (!file || isProcessing) {
            return;
        }

        if (!/\.(pdf|txt)$/i.test(file.name)) {

            showNotification(
                "Only PDF and TXT files are supported.",
                true
            );

            return;
        }

        if (file.size === 0) {

            showNotification(
                "The selected file is empty.",
                true
            );

            return;
        }

        if (file.size > 10 * 1024 * 1024) {

            showNotification(
                "Maximum document size is 10 MB.",
                true
            );

            return;
        }

        changeDoc(file);
    });

    // =========================================
    // UPLOAD AND DELETE DOCUMENTS
    // =========================================

    async function changeDoc(file, docId = null) {

        if (isProcessing) {
            return;
        }

        setProcessing(true);

        progress.hidden = false;

        progress.textContent = file
            ? `Uploading and indexing ${file.name}...`
            : "Deleting document...";

        try {

            if (file && !activeConversationId) {

                await createConversation();
            }

            if (!activeConversationId) {

                throw new Error(
                    "No active conversation."
                );
            }

            const url = docsURL(
                activeConversationId
            );

            const enableMode = Boolean(file) || mode.checked;

            if (file) {

                const body = new FormData();

                body.append("file", file);

                await apiRequest(

                    url,

                    {
                        method: "POST",
                        body
                    }
                );

                showNotification(
                    "Document uploaded and indexed successfully."
                );

            } else {

                await apiRequest(

                    url + "/" + encodeURIComponent(docId),

                    {
                        method: "DELETE"
                    }
                );

                showNotification(
                    "Document deleted successfully."
                );
            }

            await loadDocs(enableMode);

        } catch (error) {

            showNotification(
                error.message,
                true
            );

        } finally {

            progress.hidden = true;

            setProcessing(false);

            messageInput.focus();
        }
    }

    // =========================================
    // RENDER DOCUMENT EVIDENCE
    // =========================================

    function renderDocumentSources(reply, sources) {

        if (
            !reply ||
            !Array.isArray(sources) ||
            sources.length === 0
        ) {

            return;
        }

        const content = reply.querySelector(
            ".message-content"
        );

        if (!content) {
            return;
        }

        if (content.querySelector(".document-sources")) {
            return;
        }

        const box = label(
            "details",
            "document-sources",
            ""
        );

        box.append(

            label(
                "summary",
                "",
                `View evidence (${sources.length})`
            )
        );

        for (const source of sources) {

            const item = label(
                "div",
                "source-item",
                ""
            );

            item.append(

                label(
                    "div",
                    "source-title",
                    `${source.filename} · Page ${source.page_number}`
                ),

                label(
                    "div",
                    "source-meta",
                    `Source ${source.source_id} · Evidence ${source.evidence_id}`
                ),

                label(
                    "div",
                    "source-quote",
                    source.quote
                )
            );

            box.append(item);
        }

        content.append(box);
    }

    // =========================================
    // DOCUMENT QUESTION ANSWERING
    // =========================================

    async function askDocs(text) {

        if (isProcessing || !text.trim()) {
            return;
        }

        if (text.length > 2000) {

            showNotification(
                "Document questions can contain up to 2,000 characters.",
                true
            );

            return;
        }

        const id = activeConversationId;

        if (!id || panel.hidden) {

            showNotification(
                "Upload a document first.",
                true
            );

            return;
        }

        setProcessing(true, true);

        typingIndicator.textContent =
            "Reading documents...";

        try {

            const data = await apiRequest(

                docsURL(id) + "/ask",

                jsonOptions(
                    "POST",
                    {
                        question: text
                    }
                )
            );

            if (id !== activeConversationId) {
                return;
            }

            if (typeof data.response !== "string") {

                throw new Error(
                    "Invalid document response received."
                );
            }

            // Display user question

            addMessage("user", text);

            messageInput.value = "";

            messageInput.style.height = "auto";

            // Display document response

            const reply = addMessage(

                "assistant",

                data.response,

                {
                    agent: "Documents",
                    execution_mode: "document"
                }
            );

            // Display original evidence

            renderDocumentSources(
                reply,
                data.sources
            );

            if (data.memory_warning) {

                showNotification(
                    data.memory_warning,
                    true
                );
            }

            scrollToBottom();

            // Refresh conversation title and statistics

            try {

                await loadConversations();

                await loadStatistics();

            } catch (error) {

                showNotification(
                    "Unable to refresh conversation statistics.",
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

            messageInput.focus();
        }
    }

    // =========================================
    // SECURE MARKDOWN RENDERING
    // =========================================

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

            clean.querySelectorAll("[class]")
                .forEach((element) => {

                    const language = [
                        ...element.classList
                    ].find(

                        (name) =>
                            /^language-[a-z0-9_+#.-]+$/i.test(name)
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

            // =====================================
            // CODE BLOCKS AND COPY BUTTONS
            // =====================================

            target.querySelectorAll("pre > code")
                .forEach((code) => {

                    const original = code.textContent;

                    const languageClass = [
                        ...code.classList
                    ].find(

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

                    const languageLabel =
                        document.createElement("span");

                    languageLabel.textContent = language;

                    const copy =
                        document.createElement("button");

                    copy.type = "button";

                    copy.className = "copy-code-btn";

                    copy.textContent = "Copy code";

                    copy.addEventListener(
                        "click",
                        async () => {

                            try {

                                await navigator.clipboard.writeText(
                                    original
                                );

                                copy.textContent = "Copied!";

                            } catch {

                                copy.textContent =
                                    "Copy manually";
                            }

                            setTimeout(() => {

                                copy.textContent = "Copy code";

                            }, 1800);
                        }
                    );

                    if (window.hljs) {

                        try {

                            window.hljs.highlightElement(
                                code
                            );

                        } catch {

                            code.textContent = original;
                        }
                    }

                    toolbar.append(
                        languageLabel,
                        copy
                    );

                    pre.replaceWith(wrapper);

                    wrapper.append(toolbar, pre);
                });

            // =====================================
            // RESPONSIVE MARKDOWN TABLES
            // =====================================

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

    // =========================================
    // MESSAGE METADATA
    // =========================================

    function createMeta(text) {

        const span = document.createElement("span");

        span.textContent = text;

        return span;
    }

    // =========================================
    // ADD CHAT MESSAGE
    // =========================================

    function addMessage(
        role,
        text,
        data = {},
        autoScroll = true
    ) {

        welcomeScreen.hidden = true;

        const isUser = role === "user";

        const isDocument =
            data.execution_mode === "document";

        const message = document.createElement("div");

        message.className = isUser
            ? "message user"
            : "message assistant";

        if (
            data.success === false &&
            !isDocument
        ) {

            message.classList.add("error");
        }

        const avatar = label(
            "div",
            "message-avatar",
            isUser ? "S" : "A"
        );

        const content = label(
            "div",
            "message-content",
            ""
        );

        const header = label(
            "div",
            "message-header",
            ""
        );

        if (isUser) {

            header.textContent = "You";

        } else if (isDocument) {

            header.textContent = "AgentOS • Documents";

        } else if (data.execution_mode === "tool") {

            header.textContent =
                `AgentOS • ${data.tool || "Local Tool"}`;

        } else {

            header.textContent =
                `AgentOS • ${data.agent || "AI Assistant"}`;
        }

        const messageText = label(
            "div",
            "message-text",
            ""
        );

        if (

            role === "assistant" &&

            data.success === true &&

            data.execution_mode !== "tool" &&

            !isDocument

        ) {

            renderMarkdown(text, messageText);

        } else {

            messageText.textContent = text;
        }

        content.append(header, messageText);

        // =====================================
        // RESPONSE METADATA
        // =====================================

        if (role === "assistant" && !isDocument) {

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

        return message;
    }

    // =========================================
    // RENDER CONVERSATION HISTORY
    // =========================================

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

            const empty = label(

                "p",

                "empty-history",

                search
                    ? "No matching conversations."
                    : "No conversations yet."
            );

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

            // Open conversation

            const open = document.createElement("button");

            open.className = "conversation-open";
            open.type = "button";
            open.disabled = isProcessing;
            open.title = conversation.title;

            const name = label(
                "span",
                "conversation-name",
                conversation.title
            );

            const count = conversation.message_count ?? 0;

            const details = label(

                "span",

                "conversation-details",

                `${count} ${count === 1 ? "message" : "messages"}`
            );

            open.append(name, details);

            open.addEventListener("click", () => {

                openConversation(conversation.id);
            });

            // Conversation actions

            const actions = label(
                "div",
                "conversation-actions",
                ""
            );

            // Rename button

            const rename = label(
                "button",
                "icon-btn",
                "✎"
            );

            rename.type = "button";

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

            const remove = label(
                "button",
                "icon-btn delete-btn",
                "🗑"
            );

            remove.type = "button";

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

    // =========================================
    // LOAD CONVERSATIONS
    // =========================================

    async function loadConversations() {

        const data = await apiRequest(
            "/api/conversations"
        );

        conversations = data.conversations || [];

        renderConversationList();

        const current = conversations.find(

            (item) =>
                item.id === activeConversationId
        );

        if (current) {

            conversationTitle.textContent =
                current.title;
        }

        return conversations;
    }

    // =========================================
    // CREATE CONVERSATION
    // =========================================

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

    // =========================================
    // START NEW CHAT
    // =========================================

    function startNewChat() {

        if (isProcessing) {
            return;
        }

        activeConversationId = null;

        saveActiveConversation(null);

        drawDocs();

        clearChatDisplay();

        conversationTitle.textContent = "New Chat";

        searchInput.value = "";

        renderConversationList();

        closeSidebar();

        messageInput.focus();
    }

    // =========================================
    // RESTORE CONVERSATION AND DOCUMENTS
    // =========================================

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

        // Restore uploaded documents

        await loadDocs();

        // Restore saved messages

        const messages = conversation.messages || [];

        messages.forEach((message) => {

            const metadata = message.metadata || {};

            const isDocument =
                metadata.execution_mode === "document";

            const restoredMessage = addMessage(

                message.role,

                message.content,

                metadata,

                false
            );

            // Restore document citations

            if (

                message.role === "assistant" &&

                isDocument &&

                Array.isArray(metadata.sources)

            ) {

                renderDocumentSources(

                    restoredMessage,

                    metadata.sources
                );
            }
        });

        renderConversationList();

        scrollToBottom();

        closeSidebar();
    }

    // =========================================
    // OPEN CONVERSATION
    // =========================================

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

    // =========================================
    // RENAME CONVERSATION
    // =========================================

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

                `/api/conversations/${encodeURIComponent(
                    conversation.id
                )}`,

                jsonOptions(
                    "PATCH",
                    {
                        title
                    }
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

            } catch {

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

    // =========================================
    // DELETE CONVERSATION
    // =========================================

    async function deleteConversation(conversation) {

        if (isProcessing) {
            return;
        }

        const confirmed = window.confirm(

            `Delete "${conversation.title}"?\n\n` +

            `This conversation contains ` +

            `${conversation.message_count} messages.\n\n` +

            "Associated documents and saved evidence " +

            "will also be deleted.\n\n" +

            "This action cannot be undone."
        );

        if (!confirmed) {
            return;
        }

        setProcessing(true);

        try {

            await apiRequest(

                `/api/conversations/${encodeURIComponent(
                    conversation.id
                )}`,

                {
                    method: "DELETE"
                }
            );

            conversations = conversations.filter(

                (item) =>
                    item.id !== conversation.id
            );

            if (
                activeConversationId === conversation.id
            ) {

                activeConversationId = null;

                saveActiveConversation(null);

                drawDocs();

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

    // =========================================
    // READ REAL-TIME STREAM
    // =========================================

    async function readReply(
        text,
        conversationId,
        signal,
        onEvent
    ) {

        const response = await fetch(

            `${API_BASE}/api/chat/stream`,

            {

                ...jsonOptions(

                    "POST",

                    {
                        message: text,
                        conversation_id: conversationId
                    }
                ),

                signal
            }
        );

        if (!response.ok) {

            const body = await response.json()
                .catch(() => ({}));

            const error = new Error(

                typeof body.detail === "string"
                    ? body.detail
                    : `Request failed (${response.status}).`
            );

            error.status = response.status;

            throw error;
        }

        if (!response.body) {

            throw new Error(
                "Streaming response unavailable."
            );
        }

        const reader = response.body.getReader();

        const decoder = new TextDecoder();

        let buffer = "";

        try {

            while (true) {

                const { done, value } =
                    await reader.read();

                buffer += decoder.decode(

                    value,

                    {
                        stream: !done
                    }
                );

                const lines = buffer.split("\n");

                buffer = done
                    ? ""
                    : lines.pop();

                for (const line of lines) {

                    if (!line.trim()) {
                        continue;
                    }

                    const event = JSON.parse(line);

                    if (
                        event.type === "done" ||
                        event.type === "error"
                    ) {

                        return event;
                    }

                    onEvent(event);
                }

                if (done) {

                    throw new Error(
                        "Stream ended before completion. " +
                        "Check chat history."
                    );
                }
            }

        } finally {

            reader.releaseLock();
        }
    }

    // =========================================
    // STOP GENERATION BUTTON
    // =========================================

    sendBtn.addEventListener("click", (event) => {

        if (!activeStream) {
            return;
        }

        event.preventDefault();

        sendBtn.disabled = true;

        sendBtn.textContent = "Stopping...";

        activeStream.abort();
    });

    // =========================================
    // REAL-TIME AI RESPONSE GENERATION
    // =========================================

    async function streamReply(text, conversationId) {

        const controller = new AbortController();

        activeStream = controller;

        let preview = null;

        let partial = "";

        let timer = null;

        let agent = "AI Assistant";

        function atBottom() {

            return (

                chatContainer.scrollHeight -

                chatContainer.scrollTop -

                chatContainer.clientHeight

            ) < 90;
        }

        function paint() {

            timer = null;

            if (!preview) {
                return;
            }

            const follow = atBottom();

            renderMarkdown(

                partial,

                preview.querySelector(
                    ".message-text"
                )
            );

            if (follow) {

                scrollToBottom();
            }
        }

        try {

            return await readReply(

                text,

                conversationId,

                controller.signal,

                (event) => {

                    // Handle generation status

                    if (event.type === "status") {

                        sendBtn.disabled = false;

                        sendBtn.classList.add(
                            "stopping"
                        );

                        sendBtn.textContent = "■ Stop";

                        agent = event.agent || agent;

                        typingIndicator.textContent =
                            event.stage === "routing"
                                ? "Choosing an agent..."
                                : `${agent} is thinking...`;

                    }

                    // Handle incoming text chunks

                    else if (event.type === "delta") {

                        if (typeof event.text !== "string") {

                            throw new Error(
                                "Invalid response chunk."
                            );
                        }

                        partial += event.text;

                        if (!preview) {

                            typingIndicator.hidden = true;

                            preview = addMessage(

                                "assistant",

                                "",

                                {
                                    agent
                                }
                            );

                            preview.classList.add(
                                "streaming"
                            );

                            paint();

                        } else if (timer === null) {

                            timer = setTimeout(
                                paint,
                                90
                            );
                        }
                    }
                }
            );

        } catch (error) {

            if (controller.signal.aborted) {

                return {

                    stopped: true,

                    partial,

                    agent
                };
            }

            controller.abort();

            throw error;

        } finally {

            clearTimeout(timer);

            preview?.remove();

            activeStream = null;

            sendBtn.disabled = true;

            sendBtn.classList.remove("stopping");

            sendBtn.textContent = "Send ➤";

            typingIndicator.hidden = true;
        }
    }

    // =========================================
    // SEND MESSAGE
    // =========================================

    async function sendMessage(message) {

        const text = message.trim();

        if (!text || isProcessing) {

            return;
        }

        // Document intelligence mode

        if (mode.checked) {

            return askDocs(text);
        }

        // Normal chat validation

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

            // Create conversation if necessary

            if (!activeConversationId) {

                await createConversation();
            }

            const conversationId = activeConversationId;

            // Display user message

            addMessage("user", text);

            displayed = true;

            messageInput.value = "";

            messageInput.style.height = "auto";

            // Generate streaming response

            const data = await streamReply(
                text,
                conversationId
            );

            // =====================================
            // INTERRUPTED GENERATION
            // =====================================

            if (data.stopped) {

                const stopped = addMessage(

                    "assistant",

                    data.partial ||
                        "Generation stopped before the first response.",

                    {
                        agent: data.agent
                    }
                );

                stopped.classList.add("stopped");

                if (data.partial) {

                    renderMarkdown(

                        data.partial,

                        stopped.querySelector(
                            ".message-text"
                        )
                    );
                }

                stopped.querySelector(
                    ".message-header"
                ).textContent += " • Stopped";

                showNotification(
                    "Generation stopped. Partial replies are not saved."
                );
            }

            // =====================================
            // SUCCESSFUL RESPONSE
            // =====================================

            else if (data.success) {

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
            }

            // =====================================
            // FAILED RESPONSE
            // =====================================

            else {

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

            // Refresh conversation history

            try {

                await loadConversations();

            } catch {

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

            // Conversation no longer exists

            if (error.status === 404) {

                activeConversationId = null;

                saveActiveConversation(null);

                drawDocs();

                conversationTitle.textContent =
                    "Conversation unavailable";

                showNotification(

                    "This chat is unavailable. " +
                    "Click New Chat to continue.",

                    true
                );

                try {

                    await loadConversations();

                } catch (refreshError) {

                    console.error(refreshError);
                }
            }

            // Concurrent request protection

            if (error.status === 409) {

                showNotification(

                    "This conversation is already " +
                    "processing a request.",

                    true
                );
            }

            console.error("Chat error:", error);

        } finally {

            setProcessing(false);

            messageInput.focus();

            await loadStatistics();
        }
    }

    // =========================================
    // CHAT FORM SUBMISSION
    // =========================================

    chatForm.addEventListener("submit", (event) => {

        event.preventDefault();

        if (activeStream || isProcessing) {
            return;
        }

        sendMessage(messageInput.value);
    });

    // =========================================
    // KEYBOARD MESSAGE SUBMISSION
    // =========================================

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

    // =========================================
    // AUTO-RESIZE MESSAGE INPUT
    // =========================================

    messageInput.addEventListener("input", () => {

        messageInput.style.height = "auto";

        messageInput.style.height =

            `${Math.min(
                messageInput.scrollHeight,
                150
            )}px`;
    });

    // =========================================
    // NEW CHAT BUTTON
    // =========================================

    newChatBtn.addEventListener(
        "click",
        startNewChat
    );

    // =========================================
    // CONVERSATION SEARCH
    // =========================================

    searchInput.addEventListener(
        "input",
        renderConversationList
    );

    // =========================================
    // SUGGESTION CARDS
    // =========================================

    document.querySelectorAll(".suggestion-card")
        .forEach((card) => {

            card.addEventListener("click", () => {

                const prompt = card.dataset.prompt;

                if (prompt && !isProcessing) {

                    sendMessage(prompt);
                }
            });
        });

    // =========================================
    // INITIALIZE APPLICATION
    // =========================================

    async function initialize() {

        console.log("AgentOS frontend initialized");

        console.log("Real-time streaming enabled");

        console.log("Document intelligence enabled");

        setProcessing(true);

        try {

            await loadStatistics();

            await loadConversations();

            const savedId = getSavedConversation();

            const savedConversation = conversations.find(

                (item) => item.id === savedId
            );

            if (savedConversation) {

                await restoreConversation(
                    savedConversation.id
                );

            } else {

                activeConversationId = null;

                saveActiveConversation(null);

                drawDocs();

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

    // =========================================
    // AUTOMATIC STATISTICS REFRESH
    // =========================================

    setInterval(loadStatistics, 5000);

    // =========================================
    // START APPLICATION
    // =========================================

    initialize();

});