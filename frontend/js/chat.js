// 채팅 화면: 웰컴 메시지 → FAQ 고정 답변(1단계) / 직접 질문하기 RAG(2단계) / 문의하기(3단계)
import { askQuestion, getFaqCategories } from "./api.js";
import { createElement, formatTime, showToast } from "./dom.js";

const BOT_NAME = "황닭이";
const MAX_HISTORY = 6;

const chatBody = document.getElementById("chatBody");
const chatForm = document.getElementById("chatForm");
const chatInput = document.getElementById("chatInput");
const sendButton = document.getElementById("sendButton");

const sessionId = crypto.randomUUID();
let faqCategories = [];
let chatHistory = [];
let isWaiting = false;
let onOpenInquiry = () => {};

// ---------- 메시지 그리기 ----------
function scrollToBottom() {
  requestAnimationFrame(() => {
    chatBody.scrollTop = chatBody.scrollHeight;
  });
}

function appendBotMessage(...contentNodes) {
  const message = createElement("div", { className: "message message--bot" }, [
    createElement("div", { className: "avatar", text: "🍗", attributes: { "aria-hidden": "true" } }),
    createElement("div", { className: "message__content" }, [
      createElement("span", { className: "message__name", text: BOT_NAME }),
      ...contentNodes,
      createElement("span", { className: "message__time", text: formatTime() }),
    ]),
  ]);
  chatBody.append(message);
  scrollToBottom();
  return message;
}

function appendUserMessage(text) {
  chatBody.append(
    createElement("div", { className: "message message--user" }, [
      createElement("div", { className: "message__content" }, [
        createElement("div", { className: "bubble", text }),
        createElement("span", { className: "message__time", text: formatTime() }),
      ]),
    ]),
  );
  scrollToBottom();
}

function createBubble(text) {
  return createElement("div", { className: "bubble", text });
}

function createQuickReplies(replies) {
  return createElement(
    "div",
    { className: "quick-replies" },
    replies.map(({ label, onClick, isBrand }) =>
      createElement("button", { className: isBrand ? "chip chip--brand" : "chip", text: label, attributes: { type: "button" }, onClick }),
    ),
  );
}

function createDefaultQuickReplies() {
  return createQuickReplies([
    { label: "처음으로", onClick: showWelcome },
    { label: "💬 직접 질문하기", onClick: startDirectQuestion },
    { label: "📝 문의하기", onClick: () => onOpenInquiry(), isBrand: true },
  ]);
}

function showTyping() {
  return appendBotMessage(
    createElement("div", { className: "bubble typing", attributes: { "aria-label": "답변 작성 중" } }, [
      createElement("span"),
      createElement("span"),
      createElement("span"),
    ]),
  );
}

// ---------- 웰컴 메시지 ----------
function createCategoryGrid() {
  return createElement(
    "div",
    { className: "category-grid" },
    faqCategories.map((category) =>
      createElement(
        "button",
        { className: "category-button", attributes: { type: "button" }, onClick: () => showCategory(category) },
        [
          createElement("span", { className: "category-button__icon", text: category.icon, attributes: { "aria-hidden": "true" } }),
          createElement("span", { text: category.name }),
        ],
      ),
    ),
  );
}

export function showWelcome() {
  const card = createElement("div", { className: "card" }, [
    createElement("p", { className: "card__title", text: "안녕하세요! BBQ 상담 챗봇 황닭이예요 🍗" }),
    createElement("p", {
      className: "card__text",
      text: "궁금한 내용을 아래에서 골라 주세요.\n원하는 답이 없으면 직접 질문하거나 1:1 문의를 남길 수 있어요.",
    }),
    createElement("p", { className: "card__section-label", text: "자주 묻는 질문" }),
    faqCategories.length
      ? createCategoryGrid()
      : createElement("p", { className: "card__text", text: "FAQ 데이터를 불러오지 못했어요. (data/faq.json 확인)" }),
    createElement("div", { className: "action-row" }, [
      createElement("button", {
        className: "solid-button",
        text: "💬 직접 질문하기",
        attributes: { type: "button" },
        onClick: startDirectQuestion,
      }),
      createElement("button", {
        className: "outline-button",
        text: "📝 문의하기",
        attributes: { type: "button" },
        onClick: () => onOpenInquiry(),
      }),
    ]),
  ]);
  appendBotMessage(card);
}

// ---------- 1단계: FAQ 키워드 고정 답변 ----------
function showCategory(category) {
  appendUserMessage(category.name);
  const keywordList = createElement(
    "ul",
    { className: "keyword-list" },
    category.items.map((item) =>
      createElement("li", {}, [
        createElement("button", {
          className: "keyword-button",
          text: item.keyword,
          attributes: { type: "button" },
          onClick: () => showFaqAnswer(item),
        }),
      ]),
    ),
  );
  appendBotMessage(
    createElement("div", { className: "card" }, [
      createElement("p", { className: "card__title", text: `${category.icon} ${category.name}` }),
      createElement("p", { className: "card__text", text: "궁금한 키워드를 선택해 주세요." }),
      keywordList,
    ]),
  );
}

function showFaqAnswer(item) {
  appendUserMessage(item.keyword);
  appendBotMessage(
    createElement("span", { className: "stage-badge", text: "자주 묻는 질문" }),
    createBubble(`Q. ${item.question}\n\n${item.answer}`),
    createDefaultQuickReplies(),
  );
  chatHistory.push({ role: "user", content: item.question }, { role: "assistant", content: item.answer });
}

// ---------- 2단계: 직접 질문하기 (RAG + LLM) ----------
function startDirectQuestion() {
  appendUserMessage("직접 질문하기");
  appendBotMessage(
    createBubble("궁금한 내용을 아래 입력창에 자유롭게 적어 주세요.\n예) 맵지 않은 순살 메뉴 추천해 줘, 쏘이뿜 알레르기 성분 알려줘"),
  );
  chatForm.classList.add("is-highlighted");
  chatInput.focus();
}

function createSourceList(sources) {
  if (!sources?.length) return null;
  return createElement("div", { className: "source-list" }, [
    createElement("span", { text: "참고 자료" }),
    ...sources.map((source) => createElement("span", { className: "source-tag", text: source.title })),
  ]);
}

async function sendQuestion(message) {
  if (isWaiting) return;
  isWaiting = true;
  updateSendButton();
  chatForm.classList.remove("is-highlighted");

  appendUserMessage(message);
  const typingMessage = showTyping();

  try {
    const response = await askQuestion({ sessionId, message, history: chatHistory.slice(-MAX_HISTORY) });
    typingMessage.remove();

    const replies = response.needsInquiry
      ? createQuickReplies([
          { label: "📝 1:1 문의 남기기", onClick: () => onOpenInquiry(), isBrand: true },
          { label: "처음으로", onClick: showWelcome },
        ])
      : createDefaultQuickReplies();

    appendBotMessage(
      createElement("span", { className: "stage-badge", text: "AI 답변" }),
      createBubble(response.answer),
      createSourceList(response.sources),
      replies,
    );
    chatHistory.push({ role: "user", content: message }, { role: "assistant", content: response.answer });
  } catch (error) {
    typingMessage.remove();
    appendBotMessage(createBubble(error.message), createDefaultQuickReplies());
  } finally {
    isWaiting = false;
    updateSendButton();
  }
}

// ---------- 입력창 ----------
function updateSendButton() {
  sendButton.disabled = isWaiting || chatInput.value.trim().length === 0;
}

function resizeInput() {
  chatInput.style.height = "auto";
  chatInput.style.height = `${Math.min(chatInput.scrollHeight, 120)}px`;
}

function handleSubmit(event) {
  event.preventDefault();
  const message = chatInput.value.trim();
  if (!message || isWaiting) return;
  chatInput.value = "";
  resizeInput();
  sendQuestion(message);
}

// ---------- 시작 ----------
export function restartChat() {
  chatBody.replaceChildren(createElement("div", { className: "date-chip", text: "오늘" }));
  chatHistory = [];
  showWelcome();
}

export async function initChat({ openInquiry }) {
  onOpenInquiry = openInquiry;
  chatInput.addEventListener("input", () => {
    resizeInput();
    updateSendButton();
  });
  chatInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) handleSubmit(event);
  });
  chatForm.addEventListener("submit", handleSubmit);

  try {
    faqCategories = await getFaqCategories();
  } catch (error) {
    showToast(error.message);
  }
  restartChat();
}
