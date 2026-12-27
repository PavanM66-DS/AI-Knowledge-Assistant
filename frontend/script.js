
const API_URL = "http://127.0.0.1:8000";


// =====================================
// 1. AUTHENTICATION
// =====================================

const token = sessionStorage.getItem("access_token");

if (!token) {
    window.location.href = "login.html";
}


async function apiFetch(url, options = {}) {

    const headers = {
        ...options.headers,
        "Authorization": `Bearer ${sessionStorage.getItem("access_token")}`
    };

    if (
        !(options.body instanceof FormData) &&
        options.body !== undefined &&
        !headers["Content-Type"]
    ) {
        headers["Content-Type"] = "application/json";
    }

    const response = await fetch(url, {
        ...options,
        headers
    });

    if (response.status === 401) {

        sessionStorage.clear();
        window.location.href = "login.html";

        throw new Error("Session expired. Please login again.");
    }

    return response;
}


async function getResponseData(response) {
    return await response.json();
}


// User email

const userEmail = document.getElementById("userEmail");

if (userEmail) {
    userEmail.textContent =
        sessionStorage.getItem("user_email") || "";
}


// Logout

const logoutBtn = document.getElementById("logoutBtn");

if (logoutBtn) {

    logoutBtn.addEventListener("click", () => {

        sessionStorage.removeItem("access_token");
        sessionStorage.removeItem("user_email");

        window.location.href = "login.html";

    });

}



// =====================================
// 2. HTML ELEMENTS
// =====================================

const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const chatMessages = document.getElementById("chat-messages");

const newChatBtn = document.getElementById("new-chat-btn");
const conversationList = document.getElementById("conversation-list");
const sendBtn = document.getElementById("send-btn");


// Document Elements

const documentFile = document.getElementById("documentFile");
const uploadDocumentBtn = document.getElementById("uploadDocumentBtn");
const uploadStatus = document.getElementById("uploadStatus");

const documentList = document.getElementById("documentList");
const refreshDocumentsBtn = document.getElementById("refreshDocumentsBtn");

const ragQuestion = document.getElementById("ragQuestion");
const askRagBtn = document.getElementById("askRagBtn");
const ragAnswer = document.getElementById("ragAnswer");


// Current conversation

let currentConversationId = null;



// =====================================
// 3. SCROLL TO BOTTOM
// =====================================

function scrollToBottom() {

    chatMessages.scrollTop = chatMessages.scrollHeight;

}



// =====================================
// 4. DISPLAY CHAT MESSAGE
// =====================================

function displayMessage(role, content) {

    const welcome = document.querySelector(".welcome-message");

    if (welcome) {
        welcome.remove();
    }

    const messageDiv = document.createElement("div");

    messageDiv.className = `message ${role}`;

    const roleDiv = document.createElement("div");

    roleDiv.className = "message-role";

    roleDiv.textContent =
        role === "user" ? "You" : "AI Assistant";

    const contentDiv = document.createElement("div");

    contentDiv.className = "message-content";

    contentDiv.textContent = content;

    messageDiv.appendChild(roleDiv);
    messageDiv.appendChild(contentDiv);

    chatMessages.appendChild(messageDiv);

    scrollToBottom();

}



// =====================================
// 5. DISPLAY RAG RESPONSE
// =====================================

function displayRagResponse(data, question) {

    const welcome = document.querySelector(".welcome-message");

    if (welcome) {
        welcome.remove();
    }

    // Remove previous RAG response

    ragAnswer.replaceChildren();

    const responseContainer = document.createElement("div");

    responseContainer.className = "message assistant rag-response";


    // User question

    const questionRole = document.createElement("div");

    questionRole.className = "message-role";

    questionRole.textContent = "Your document question";


    const questionContent = document.createElement("div");

    questionContent.className = "message-content user";

    questionContent.textContent = question;


    responseContainer.appendChild(questionRole);
    responseContainer.appendChild(questionContent);


    // AI Answer

    const answerRole = document.createElement("div");

    answerRole.className = "message-role";

    answerRole.textContent = "AI Assistant";


    const answerContent = document.createElement("div");

    answerContent.className = "message-content";

    answerContent.textContent = data.answer;


    responseContainer.appendChild(answerRole);
    responseContainer.appendChild(answerContent);


    // Sources heading

    const sourcesHeading = document.createElement("h3");

    sourcesHeading.textContent = "Sources Used";

    responseContainer.appendChild(sourcesHeading);


    // Source documents

    if (data.sources && data.sources.length > 0) {

        data.sources.forEach((source, index) => {

            const sourceContainer = document.createElement("div");

            sourceContainer.className = "rag-source";


            const filename = document.createElement("strong");

            filename.textContent =
                `${index + 1}. ${source.filename}`;


            const chunkInfo = document.createElement("p");

            chunkInfo.textContent =
                `Chunk: ${source.chunk_index}`;


            const sourceContent = document.createElement("p");

            sourceContent.textContent = source.content;


            sourceContainer.appendChild(filename);

            sourceContainer.appendChild(chunkInfo);

            sourceContainer.appendChild(sourceContent);


            responseContainer.appendChild(sourceContainer);

        });

    } else {

        const noSources = document.createElement("p");

        noSources.textContent = "No relevant sources found.";

        responseContainer.appendChild(noSources);

    }


    ragAnswer.appendChild(responseContainer);

    scrollToBottom();

}



// =====================================
// 6. SEND NORMAL CHAT MESSAGE
// =====================================

chatForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const message = userInput.value.trim();

    if (!message) return;


    displayMessage("user", message);

    userInput.value = "";

    sendBtn.disabled = true;

    sendBtn.textContent = "Thinking...";


    try {

        const response = await apiFetch(
            `${API_URL}/api/chat`,
            {
                method: "POST",
                body: JSON.stringify({
                    message: message,
                    conversation_id: currentConversationId
                })
            }
        );


        if (!response.ok) {

            const error = await getResponseData(response);

            throw new Error(error.detail || "API request failed");

        }


        const data = await getResponseData(response);

        currentConversationId = data.conversation_id;

        displayMessage("assistant", data.ai_response);

        await loadConversations();

    }

    catch (error) {

        displayMessage("assistant", "Error: " + error.message);

        console.error(error);

    }

    finally {

        sendBtn.disabled = false;

        sendBtn.textContent = "Send";

        userInput.focus();

    }

});



// =====================================
// 7. START NEW CONVERSATION
// =====================================

newChatBtn.addEventListener("click", function () {

    currentConversationId = null;

    ragAnswer.replaceChildren();

    ragQuestion.value = "";

    chatMessages.innerHTML = `
        <div class="welcome-message">
            <h1>How can I help you today?</h1>
            <p>Chat with your local AI or ask questions about your uploaded documents.</p>
        </div>
    `;

    document.querySelectorAll(".conversation-item")
        .forEach(item => item.classList.remove("active"));

});



// =====================================
// 8. LOAD ALL CONVERSATIONS
// =====================================

async function loadConversations() {

    try {

        const response = await apiFetch(
            `${API_URL}/api/conversations`
        );


        if (!response.ok) {

            const error = await getResponseData(response);

            throw new Error(error.detail || "Unable to load conversations");

        }


        const data = await getResponseData(response);

        conversationList.replaceChildren();


        data.forEach(conversation => {

            const item = document.createElement("div");

            item.className = "conversation-item";

            item.dataset.conversationId =
                conversation.conversation_id;

            item.textContent = conversation.title;


            if (
                conversation.conversation_id === currentConversationId
            ) {
                item.classList.add("active");
            }


            item.addEventListener("click", function () {

                loadConversation(conversation.conversation_id);

            });


            conversationList.appendChild(item);

        });

    }

    catch (error) {

        console.error("Conversation loading error:", error);

    }

}



// =====================================
// 9. LOAD INDIVIDUAL CONVERSATION
// =====================================

async function loadConversation(conversationId) {

    try {

        const response = await apiFetch(
            `${API_URL}/api/conversations/${encodeURIComponent(conversationId)}`
        );


        if (!response.ok) {

            const error = await getResponseData(response);

            throw new Error(error.detail || "Unable to load conversation");

        }


        const data = await getResponseData(response);


        if (!Array.isArray(data)) {

            throw new Error("Invalid conversation response from server.");

        }


        currentConversationId = conversationId;

        ragAnswer.replaceChildren();

        ragQuestion.value = "";

        chatMessages.innerHTML = "";


        data.forEach(message => {

            displayMessage(
                message.role === "user" ? "user" : "assistant",
                message.content
            );

        });


        document.querySelectorAll(".conversation-item")
            .forEach(item => item.classList.remove("active"));


        const selectedItem = [...conversationList.children].find(
            item => item.dataset.conversationId === conversationId
        );


        if (selectedItem) {
            selectedItem.classList.add("active");
        }


        scrollToBottom();

    }

    catch (error) {

        console.error("Conversation loading error:", error);

        alert("Could not load conversation: " + error.message);

    }

}



// =====================================
// 10. UPLOAD DOCUMENT
// =====================================

uploadDocumentBtn.addEventListener("click", async () => {

    const file = documentFile.files[0];


    if (!file) {

        uploadStatus.textContent =
            "Please select a PDF or TXT file.";

        return;

    }


    const formData = new FormData();

    formData.append("file", file);


    uploadDocumentBtn.disabled = true;

    uploadStatus.textContent =
        "Uploading and processing document...";


    try {

        const response = await apiFetch(
            `${API_URL}/api/documents/upload`,
            {
                method: "POST",
                body: formData
            }
        );


        const data = await getResponseData(response);


        if (!response.ok) {

            throw new Error(data.detail || "Upload failed");

        }


        uploadStatus.textContent =
            `Uploaded successfully! ${data.total_chunks} chunks created.`;


        documentFile.value = "";

        await loadDocuments();

    }

    catch (error) {

        uploadStatus.textContent = error.message;

        console.error("Document upload error:", error);

    }

    finally {

        uploadDocumentBtn.disabled = false;

    }

});



// =====================================
// 11. LOAD UPLOADED DOCUMENTS
// =====================================

async function loadDocuments() {

    try {

        const response = await apiFetch(
            `${API_URL}/api/documents/`
        );


        const data = await getResponseData(response);


        if (!response.ok) {

            throw new Error(data.detail || "Unable to load documents");

        }


        if (!Array.isArray(data)) {

            throw new Error("Invalid document list response.");

        }


        documentList.replaceChildren();


        if (data.length === 0) {

            const item = document.createElement("li");

            item.textContent = "No documents uploaded yet.";

            documentList.appendChild(item);

            return;

        }


        data.forEach(doc => {

            const item = document.createElement("li");

            item.className = "document-item";


            // Filename

            const filename = document.createElement("span");

            filename.className = "document-name";

            filename.textContent = doc.filename;


            // Delete button

            const deleteButton = document.createElement("button");

            deleteButton.type = "button";

            deleteButton.className = "delete-document-btn";

            deleteButton.textContent = "Delete";

            deleteButton.title = `Delete ${doc.filename}`;


            deleteButton.addEventListener("click", () => {

                deleteDocument(
                    doc.document_id,
                    doc.filename,
                    deleteButton
                );

            });


            item.appendChild(filename);

            item.appendChild(deleteButton);

            documentList.appendChild(item);

        });

    }

    catch (error) {

        documentList.textContent = error.message;

        console.error("Document loading error:", error);

    }

}



// =====================================
// 12. DELETE DOCUMENT
// =====================================

async function deleteDocument(documentId, filename, button) {

    const confirmed = window.confirm(
        `Are you sure you want to delete "${filename}"?\n\nThis will permanently remove the document and its stored chunks.`
    );


    if (!confirmed) return;


    button.disabled = true;

    button.textContent = "Deleting...";


    try {

        const response = await apiFetch(
            `${API_URL}/api/documents/${encodeURIComponent(documentId)}`,
            {
                method: "DELETE"
            }
        );


        const data = await getResponseData(response);


        if (!response.ok) {

            throw new Error(data.detail || "Document deletion failed");

        }


        uploadStatus.textContent =
            `"${filename}" deleted successfully.`;


        await loadDocuments();

    }

    catch (error) {

        button.disabled = false;

        button.textContent = "Delete";

        uploadStatus.textContent = error.message;

        console.error("Document deletion error:", error);

    }

}



// =====================================
// 13. REFRESH DOCUMENT LIST
// =====================================

refreshDocumentsBtn.addEventListener("click", loadDocuments);



// =====================================
// 14. ASK QUESTION USING RAG
// =====================================

askRagBtn.addEventListener("click", async () => {

    const question = ragQuestion.value.trim();


    if (!question) {

        alert("Please enter a question.");

        return;

    }


    askRagBtn.disabled = true;

    askRagBtn.textContent = "Thinking...";

    ragAnswer.replaceChildren();


    const loading = document.createElement("p");

    loading.textContent =
        "Searching documents and generating answer...";

    ragAnswer.appendChild(loading);


    try {

        const response = await apiFetch(
            `${API_URL}/api/documents/ask`,
            {
                method: "POST",
                body: JSON.stringify({
                    question: question
                })
            }
        );


        const data = await getResponseData(response);


        if (!response.ok) {

            throw new Error(data.detail || "Question failed");

        }


        displayRagResponse(data, question);

        ragQuestion.value = "";

    }

    catch (error) {

        ragAnswer.textContent = error.message;

        console.error("RAG question error:", error);

        scrollToBottom();

    }

    finally {

        askRagBtn.disabled = false;

        askRagBtn.textContent = "Ask Documents";

    }

});



// =====================================
// 15. INITIALIZE APPLICATION
// =====================================

async function initializeApp() {

    await Promise.all([
        loadConversations(),
        loadDocuments()
    ]);

}


initializeApp();
