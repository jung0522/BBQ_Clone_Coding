// DOM 헬퍼: 사용자·AI가 만든 문자열은 항상 textContent로 넣어 XSS를 막는다.
export function createElement(tagName, { className, text, attributes = {}, onClick } = {}, children = []) {
  const element = document.createElement(tagName);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
  if (onClick) element.addEventListener("click", onClick);
  for (const child of children) if (child) element.append(child);
  return element;
}

export function formatTime(date = new Date()) {
  return date.toLocaleTimeString("ko-KR", { hour: "numeric", minute: "2-digit" });
}

export function formatDateTime(isoText) {
  const date = new Date(isoText);
  const datePart = date.toLocaleDateString("ko-KR", { year: "numeric", month: "2-digit", day: "2-digit" });
  return `${datePart} ${formatTime(date)}`;
}

let toastTimer = null;

export function showToast(message) {
  const toast = document.getElementById("toast");
  toast.textContent = message;
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toast.hidden = true;
  }, 2600);
}

export function getUserKey() {
  const storageKey = "bbqChatUserKey";
  let userKey = localStorage.getItem(storageKey);
  if (!userKey) {
    userKey = crypto.randomUUID().replaceAll("-", "");
    localStorage.setItem(storageKey, userKey);
  }
  return userKey;
}
